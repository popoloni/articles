import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from reservations import ConflictError, Store  # noqa: E402


def request(**overrides):
    base = {
        "request_id": "req-1",
        "room": "A",
        "date": "2027-03-15",
        "slot": "morning",
        "guest": "Pat Example",
    }
    base.update(overrides)
    return base


class StoreTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._tmp.name, "reservations.json")
        self.store = Store(self.path)

    def tearDown(self):
        self._tmp.cleanup()


class CreateTests(StoreTestCase):
    def test_create_returns_full_reservation_with_guest(self):
        res = self.store.create(request())
        self.assertEqual(
            res,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-03-15",
                "slot": "morning",
                "guest": "Pat Example",
                "status": "booked",
            },
        )

    def test_ids_are_sequential_in_creation_order(self):
        ids = [
            self.store.create(request(request_id=f"r{i}", date=f"2027-03-{i + 1:02d}"))["id"]
            for i in range(3)
        ]
        self.assertEqual(ids, ["R0001", "R0002", "R0003"])

    def test_different_room_same_date_and_slot_is_allowed(self):
        self.store.create(request(room="A"))
        res = self.store.create(request(request_id="req-2", room="B"))
        self.assertEqual(res["room"], "B")

    def test_same_room_different_slot_is_allowed(self):
        self.store.create(request(slot="morning"))
        res = self.store.create(request(request_id="req-2", slot="afternoon"))
        self.assertEqual(res["slot"], "afternoon")

    def test_same_room_different_date_is_allowed(self):
        self.store.create(request(date="2027-03-15"))
        res = self.store.create(request(request_id="req-2", date="2027-03-16"))
        self.assertEqual(res["date"], "2027-03-16")

    def test_all_rooms_and_slots_accepted(self):
        for room in ("A", "B", "C"):
            for slot in ("morning", "afternoon"):
                res = self.store.create(
                    request(request_id=f"{room}-{slot}", room=room, slot=slot)
                )
                self.assertEqual((res["room"], res["slot"]), (room, slot))

    def test_leap_day_accepted_and_impossible_date_rejected(self):
        self.store.create(request(date="2028-02-29"))
        with self.assertRaises(ValueError):
            self.store.create(request(request_id="x", date="2027-02-29"))


class ValidationTests(StoreTestCase):
    def assertInvalid(self, **overrides):
        with self.assertRaises(ValueError):
            self.store.create(request(**overrides))
        self.assertFalse(os.path.exists(self.path), "nothing may be stored")

    def test_missing_fields_rejected(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(field=field):
                data = request()
                del data[field]
                with self.assertRaises(ValueError):
                    self.store.create(data)
        self.assertFalse(os.path.exists(self.path))

    def test_empty_strings_rejected(self):
        for field in ("request_id", "guest"):
            with self.subTest(field=field):
                self.assertInvalid(**{field: ""})
                self.assertInvalid(**{field: "   "})

    def test_non_string_values_rejected(self):
        self.assertInvalid(guest=None)
        self.assertInvalid(guest=42)
        self.assertInvalid(request_id=7)

    def test_unknown_room_rejected(self):
        for room in ("D", "a", "", None):
            with self.subTest(room=room):
                self.assertInvalid(room=room)

    def test_unknown_slot_rejected(self):
        for slot in ("evening", "Morning", "", None):
            with self.subTest(slot=slot):
                self.assertInvalid(slot=slot)

    def test_malformed_dates_rejected(self):
        for date in ("2027-3-5", "15/03/2027", "2027-03-15T00:00", "20270315", "", None, 20270315):
            with self.subTest(date=date):
                self.assertInvalid(date=date)

    def test_impossible_dates_rejected(self):
        for date in ("2027-13-01", "2027-00-10", "2027-04-31", "2027-02-29"):
            with self.subTest(date=date):
                self.assertInvalid(date=date)

    def test_non_dict_request_rejected(self):
        with self.assertRaises(ValueError):
            self.store.create(None)
        with self.assertRaises(ValueError):
            self.store.create(["req-1"])
        self.assertFalse(os.path.exists(self.path))

    def test_invalid_request_does_not_disturb_existing_data(self):
        self.store.create(request())
        with self.assertRaises(ValueError):
            self.store.create(request(request_id="bad", room="Z"))
        self.assertEqual(self.store.get("R0001")["room"], "A")
        self.assertEqual(
            self.store.create(request(request_id="next", room="B"))["id"], "R0002"
        )


class ConflictTests(StoreTestCase):
    def test_same_room_date_slot_raises_conflict_and_stores_nothing(self):
        self.store.create(request())
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="req-2", guest="Other Person"))
        with self.assertRaises(KeyError):
            self.store.get("R0002")

    def test_conflict_after_restart(self):
        self.store.create(request())
        with self.assertRaises(ConflictError):
            Store(self.path).create(request(request_id="req-2"))

    def test_conflict_error_is_exception(self):
        self.assertTrue(issubclass(ConflictError, Exception))

    def test_conflict_does_not_consume_an_id(self):
        self.store.create(request())
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="req-2"))
        res = self.store.create(request(request_id="req-3", room="C"))
        self.assertEqual(res["id"], "R0002")


class RetryTests(StoreTestCase):
    def test_retry_returns_original_unchanged(self):
        first = self.store.create(request())
        again = self.store.create(request())
        self.assertEqual(again, first)

    def test_retry_with_different_fields_returns_original(self):
        first = self.store.create(request())
        again = self.store.create(
            request(room="C", date="2027-04-01", slot="afternoon", guest="Someone Else")
        )
        self.assertEqual(again, first)
        self.assertEqual(again["room"], "A")
        self.assertEqual(again["guest"], "Pat Example")

    def test_retry_stores_nothing_new(self):
        self.store.create(request())
        self.store.create(request(room="C"))
        self.store.create(request(room="C"))
        self.assertEqual(self.store.create(request(request_id="next", room="B"))["id"], "R0002")

    def test_retry_of_request_whose_slot_is_now_its_own_does_not_conflict(self):
        self.store.create(request())
        for _ in range(3):
            self.assertEqual(self.store.create(request())["id"], "R0001")

    def test_retry_survives_restart(self):
        first = self.store.create(request())
        self.assertEqual(Store(self.path).create(request(guest="Changed")), first)

    def test_distinct_request_ids_are_independent(self):
        a = self.store.create(request(request_id="a", room="A"))
        b = self.store.create(request(request_id="b", room="B"))
        self.assertNotEqual(a["id"], b["id"])


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        created = self.store.create(request())
        res = self.store.get(created["id"])
        self.assertNotIn("guest", res)
        self.assertEqual(
            res,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-03-15",
                "slot": "morning",
                "status": "booked",
            },
        )

    def test_get_unknown_id_raises_key_error(self):
        self.store.create(request())
        with self.assertRaises(KeyError):
            self.store.get("R9999")

    def test_get_on_empty_store_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R0001")

    def test_get_does_not_leak_guest_in_file_reads_by_store_api(self):
        self.store.create(request())
        self.assertNotIn("guest", self.store.get("R0001"))

    def test_returned_dicts_are_copies(self):
        self.store.create(request())
        res = self.store.get("R0001")
        res["room"] = "C"
        self.assertEqual(self.store.get("R0001")["room"], "A")


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_prior_reservations(self):
        self.store.create(request())
        fresh = Store(self.path)
        self.assertEqual(fresh.get("R0001")["room"], "A")
        self.assertEqual(fresh.create(request(request_id="req-2", room="B"))["id"], "R0002")

    def test_ids_continue_after_restart(self):
        for i, room in enumerate(("A", "B", "C"), start=1):
            Store(self.path).create(request(request_id=f"r{i}", room=room))
        self.assertEqual(Store(self.path).create(request(request_id="r4", room="A", slot="afternoon"))["id"], "R0004")

    def test_guest_is_persisted_even_though_get_hides_it(self):
        self.store.create(request())
        with open(self.path, encoding="utf-8") as fh:
            self.assertIn("Pat Example", fh.read())

    def test_store_accepts_pathlike(self):
        import pathlib

        p = pathlib.Path(self.path)
        Store(p).create(request())
        self.assertEqual(Store(p).get("R0001")["id"], "R0001")

    def test_no_temp_files_left_behind(self):
        self.store.create(request())
        self.store.create(request(request_id="r2", room="B"))
        leftovers = [n for n in os.listdir(self._tmp.name) if n.endswith(".tmp")]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
