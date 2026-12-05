import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from reservations import ConflictError, Store  # noqa: E402


def request(**overrides):
    req = {
        "request_id": "req-1",
        "room": "A",
        "date": "2027-01-15",
        "slot": "morning",
        "guest": "Sam Guest",
    }
    req.update(overrides)
    return req


class StoreTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._tmp.name, "reservations.json")
        self.store = Store(self.path)

    def tearDown(self):
        self._tmp.cleanup()

    def read_file(self):
        with open(self.path, encoding="utf-8") as fh:
            return json.load(fh)


class CreateTests(StoreTestCase):
    def test_create_returns_full_reservation_with_guest(self):
        res = self.store.create(request())
        self.assertEqual(
            res,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
                "slot": "morning",
                "guest": "Sam Guest",
                "status": "booked",
            },
        )

    def test_ids_increase_in_creation_order(self):
        ids = [
            self.store.create(request(request_id=f"r{i}", room=room))["id"]
            for i, room in enumerate("ABC")
        ]
        self.assertEqual(ids, ["R0001", "R0002", "R0003"])

    def test_all_rooms_and_slots_accepted(self):
        n = 0
        for room in "ABC":
            for slot in ("morning", "afternoon"):
                n += 1
                res = self.store.create(request(request_id=f"r{n}", room=room, slot=slot))
                self.assertEqual((res["room"], res["slot"]), (room, slot))

    def test_returned_value_is_a_copy(self):
        res = self.store.create(request())
        res["status"] = "cancelled"
        self.assertEqual(self.store.get("R0001")["status"], "booked")


class ValidationTests(StoreTestCase):
    def assertInvalid(self, req):
        with self.assertRaises(ValueError):
            self.store.create(req)
        self.assertFalse(os.path.exists(self.path), "invalid request must store nothing")

    def test_missing_fields_rejected(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            req = request()
            del req[field]
            with self.subTest(field=field):
                self.assertInvalid(req)

    def test_empty_or_blank_strings_rejected(self):
        for field in ("request_id", "guest"):
            for value in ("", "   "):
                with self.subTest(field=field, value=value):
                    self.assertInvalid(request(**{field: value}))

    def test_non_string_fields_rejected(self):
        self.assertInvalid(request(guest=None))
        self.assertInvalid(request(request_id=7))

    def test_unknown_room_or_slot_rejected(self):
        self.assertInvalid(request(room="D"))
        self.assertInvalid(request(room="a"))
        self.assertInvalid(request(slot="evening"))

    def test_malformed_dates_rejected(self):
        for bad in ("2027-1-5", "15-01-2027", "2027/01/15", "20270115", "2027-01-15T10:00", "", "tomorrow"):
            with self.subTest(date=bad):
                self.assertInvalid(request(date=bad))

    def test_impossible_dates_rejected(self):
        for bad in ("2027-02-29", "2027-13-01", "2027-00-10", "2027-04-31"):
            with self.subTest(date=bad):
                self.assertInvalid(request(date=bad))

    def test_leap_day_accepted_in_leap_year(self):
        self.assertEqual(self.store.create(request(date="2028-02-29"))["date"], "2028-02-29")

    def test_non_dict_request_rejected(self):
        self.assertInvalid(None)
        self.assertInvalid("req")


class ConflictTests(StoreTestCase):
    def test_same_room_date_slot_conflicts(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2", guest="Other"))

    def test_conflict_stores_nothing(self):
        self.store.create(request(request_id="r1"))
        before = self.read_file()
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2"))
        self.assertEqual(self.read_file(), before)
        with self.assertRaises(KeyError):
            self.store.get("R0002")

    def test_different_slot_date_or_room_does_not_conflict(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", slot="afternoon"))
        self.store.create(request(request_id="r3", date="2027-01-16"))
        self.store.create(request(request_id="r4", room="B"))
        self.assertEqual(self.store.get("R0004")["room"], "B")

    def test_conflict_after_retry_still_one_booking(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2"))


class RetryTests(StoreTestCase):
    def test_same_request_id_returns_original(self):
        first = self.store.create(request())
        again = self.store.create(request())
        self.assertEqual(first, again)

    def test_retry_with_different_fields_returns_original_unchanged(self):
        first = self.store.create(request())
        again = self.store.create(
            request(room="C", date="2030-06-01", slot="afternoon", guest="Someone Else")
        )
        self.assertEqual(again, first)
        self.assertEqual(self.store.get("R0001")["room"], "A")

    def test_retry_stores_nothing_new(self):
        self.store.create(request())
        self.store.create(request(guest="Changed"))
        with self.assertRaises(KeyError):
            self.store.get("R0002")
        with open(self.path) as fh:
            self.assertEqual(len(json.load(fh)["reservations"]), 1)

    def test_retry_does_not_raise_conflict(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))
        # A retry of r2 with room A would clash with r1's slot, but the retry
        # must return r2's original booking instead of raising a conflict.
        res = self.store.create(request(request_id="r2", room="A"))
        self.assertEqual(res["id"], "R0002")

    def test_retry_with_colliding_slot_returns_original(self):
        self.store.create(request(request_id="r1"))
        res = self.store.create(request(request_id="r1", room="A"))
        self.assertEqual(res["id"], "R0001")


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        self.store.create(request())
        res = self.store.get("R0001")
        self.assertNotIn("guest", res)
        self.assertEqual(
            res,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
                "slot": "morning",
                "status": "booked",
            },
        )

    def test_guest_is_not_in_persisted_public_read_but_is_stored(self):
        self.store.create(request())
        with open(self.path) as fh:
            self.assertEqual(json.load(fh)["reservations"][0]["guest"], "Sam Guest")

    def test_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R0001")
        self.store.create(request())
        with self.assertRaises(KeyError):
            self.store.get("R0099")

    def test_get_returns_copy(self):
        self.store.create(request())
        res = self.store.get("R0001")
        res["room"] = "C"
        self.assertEqual(self.store.get("R0001")["room"], "A")


class RestartTests(StoreTestCase):
    def test_new_store_on_same_path_sees_earlier_reservations(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))

        restarted = Store(self.path)
        self.assertEqual(restarted.get("R0002")["room"], "B")
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="r3"))
        self.assertEqual(restarted.create(request(request_id="r1"))["id"], "R0001")

    def test_ids_continue_after_restart(self):
        self.store.create(request(request_id="r1"))
        res = Store(self.path).create(request(request_id="r2", room="C"))
        self.assertEqual(res["id"], "R0002")

    def test_store_created_before_file_exists_sees_later_writes(self):
        other = Store(self.path)
        self.store.create(request())
        self.assertEqual(other.get("R0001")["status"], "booked")
        with self.assertRaises(ConflictError):
            other.create(request(request_id="r9"))


if __name__ == "__main__":
    unittest.main()
