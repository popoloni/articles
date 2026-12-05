import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from reservations import ConflictError, Store  # noqa: E402


def request(**overrides):
    base = {
        "request_id": "req-1",
        "room": "A",
        "date": "2027-01-15",
        "slot": "morning",
        "guest": "Alex",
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
        r = self.store.create(request())
        self.assertEqual(
            r,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
                "slot": "morning",
                "guest": "Alex",
                "status": "booked",
            },
        )

    def test_ids_are_sequential_in_creation_order(self):
        ids = [
            self.store.create(request(request_id=f"r{i}", date=f"2027-01-{15 + i}"))["id"]
            for i in range(3)
        ]
        self.assertEqual(ids, ["R0001", "R0002", "R0003"])

    def test_all_rooms_and_slots_are_accepted(self):
        n = 0
        for room in ("A", "B", "C"):
            for slot in ("morning", "afternoon"):
                n += 1
                r = self.store.create(request(request_id=f"x{n}", room=room, slot=slot))
                self.assertEqual((r["room"], r["slot"]), (room, slot))

    def test_leap_day_is_a_real_date(self):
        r = self.store.create(request(date="2028-02-29"))
        self.assertEqual(r["date"], "2028-02-29")

    def test_invalid_requests_raise_value_error_and_store_nothing(self):
        bad_requests = [
            request(request_id=""),
            request(request_id="   "),
            request(request_id=None),
            request(guest=""),
            request(guest="  "),
            request(guest=None),
            request(room="D"),
            request(room="a"),
            request(room=None),
            request(slot="evening"),
            request(slot=None),
            request(date="2027-02-30"),
            request(date="2027-13-01"),
            request(date="2027-1-5"),
            request(date="15/01/2027"),
            request(date="2027-01-15T10:00"),
            request(date=None),
            request(date=20270115),
            "not a dict",
            None,
        ]
        for bad in bad_requests:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.store.create(bad)
        self.assertFalse(os.path.exists(self.path))

    def test_missing_field_raises_value_error(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(field=field):
                req = request()
                del req[field]
                with self.assertRaises(ValueError):
                    self.store.create(req)

    def test_invalid_request_after_valid_one_stores_nothing_new(self):
        self.store.create(request())
        with self.assertRaises(ValueError):
            self.store.create(request(request_id="req-2", date="2027-02-30"))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(len(json.load(fh)), 1)


class ConflictTests(StoreTestCase):
    def test_same_room_date_slot_conflicts(self):
        self.store.create(request())
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="req-2", guest="Blair"))

    def test_conflict_stores_nothing(self):
        self.store.create(request())
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="req-2"))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(len(json.load(fh)), 1)
        with self.assertRaises(KeyError):
            self.store.get("R0002")

    def test_different_room_is_not_a_conflict(self):
        self.store.create(request())
        r = self.store.create(request(request_id="req-2", room="B"))
        self.assertEqual(r["id"], "R0002")

    def test_different_date_is_not_a_conflict(self):
        self.store.create(request())
        r = self.store.create(request(request_id="req-2", date="2027-01-16"))
        self.assertEqual(r["id"], "R0002")

    def test_different_slot_is_not_a_conflict(self):
        self.store.create(request())
        r = self.store.create(request(request_id="req-2", slot="afternoon"))
        self.assertEqual(r["id"], "R0002")

    def test_conflict_is_detected_across_store_instances(self):
        self.store.create(request())
        other = Store(self.path)
        with self.assertRaises(ConflictError):
            other.create(request(request_id="req-2"))


class RetryTests(StoreTestCase):
    def test_retry_returns_original_unchanged(self):
        first = self.store.create(request())
        again = self.store.create(request())
        self.assertEqual(again, first)

    def test_retry_with_different_fields_returns_original(self):
        first = self.store.create(request())
        again = self.store.create(
            request(room="C", date="2030-06-01", slot="afternoon", guest="Someone Else")
        )
        self.assertEqual(again, first)

    def test_retry_stores_nothing_new(self):
        self.store.create(request())
        self.store.create(request(guest="Other"))
        self.store.create(request(room="C"))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(len(json.load(fh)), 1)

    def test_retry_does_not_raise_conflict(self):
        self.store.create(request(request_id="req-1"))
        self.store.create(request(request_id="req-2", room="B"))
        # req-2 retried with the same room/date/slot as req-1 must not conflict.
        r = self.store.create(request(request_id="req-2", room="A"))
        self.assertEqual(r["id"], "R0002")
        self.assertEqual(r["room"], "B")

    def test_retry_after_restart_returns_original(self):
        first = self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request(guest="Changed")), first)

    def test_request_id_is_case_sensitive(self):
        self.store.create(request(request_id="abc"))
        r = self.store.create(request(request_id="ABC", room="B"))
        self.assertEqual(r["id"], "R0002")


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        self.store.create(request())
        r = self.store.get("R0001")
        self.assertEqual(
            r,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
                "slot": "morning",
                "status": "booked",
            },
        )
        self.assertNotIn("guest", r)

    def test_get_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R0001")
        self.store.create(request())
        with self.assertRaises(KeyError):
            self.store.get("R9999")

    def test_get_sees_reservations_after_restart(self):
        self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.get("R0001")["room"], "A")
        self.assertNotIn("guest", restarted.get("R0001"))

    def test_guest_is_persisted_for_restart(self):
        self.store.create(request())
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)[0]["guest"], "Alex")


class PersistenceTests(StoreTestCase):
    def test_ids_continue_after_restart(self):
        self.store.create(request(request_id="a"))
        self.store.create(request(request_id="b", room="B"))
        restarted = Store(self.path)
        r = restarted.create(request(request_id="c", room="C"))
        self.assertEqual(r["id"], "R0003")

    def test_restarted_store_enforces_existing_conflicts(self):
        self.store.create(request())
        restarted = Store(self.path)
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="new"))

    def test_path_accepts_pathlike(self):
        import pathlib
        store = Store(pathlib.Path(self.path))
        store.create(request())
        self.assertEqual(Store(self.path).get("R0001")["id"], "R0001")

    def test_no_temp_files_left_behind(self):
        self.store.create(request())
        self.store.create(request(request_id="b", room="B"))
        leftovers = [n for n in os.listdir(self._tmp.name) if n.endswith(".tmp")]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
