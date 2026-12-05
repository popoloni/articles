import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from reservations import ConflictError, Store  # noqa: E402


def request(**overrides):
    base = {
        "request_id": "req-1",
        "room": "A",
        "date": "2026-03-10",
        "slot": "morning",
        "guest": "Pat Example",
    }
    base.update(overrides)
    return base


class StoreTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "reservations.json")
        self.store = Store(self.path)


class CreateTests(StoreTestCase):
    def test_create_returns_full_reservation_with_booked_status(self):
        res = self.store.create(request())
        self.assertEqual(
            res,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2026-03-10",
                "slot": "morning",
                "guest": "Pat Example",
                "status": "booked",
            },
        )

    def test_ids_are_sequential_in_creation_order(self):
        first = self.store.create(request(request_id="a"))
        second = self.store.create(request(request_id="b", room="B"))
        third = self.store.create(request(request_id="c", room="C"))
        self.assertEqual([first["id"], second["id"], third["id"]], ["R0001", "R0002", "R0003"])

    def test_each_valid_room_and_slot_is_accepted(self):
        i = 0
        for room in ("A", "B", "C"):
            for slot in ("morning", "afternoon"):
                i += 1
                res = self.store.create(request(request_id=f"r{i}", room=room, slot=slot))
                self.assertEqual((res["room"], res["slot"]), (room, slot))

    def test_leap_day_is_accepted(self):
        res = self.store.create(request(date="2028-02-29"))
        self.assertEqual(res["date"], "2028-02-29")

    def test_invalid_requests_raise_value_error_and_store_nothing(self):
        bad_requests = [
            request(request_id=""),
            request(request_id="   "),
            request(room=""),
            request(room="D"),
            request(room="a"),
            request(slot="evening"),
            request(slot=""),
            request(date="2026-13-01"),
            request(date="2026-02-30"),
            request(date="2025-02-29"),
            request(date="2026-3-10"),
            request(date="10/03/2026"),
            request(date="2026-03-10T09:00"),
            request(date=""),
            request(guest=""),
            request(guest="  "),
        ]
        for bad in bad_requests:
            with self.subTest(request=bad):
                with self.assertRaises(ValueError):
                    self.store.create(bad)
        self.assertFalse(os.path.exists(self.path))

    def test_missing_fields_raise_value_error(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(missing=field):
                bad = request()
                del bad[field]
                with self.assertRaises(ValueError):
                    self.store.create(bad)
        self.assertFalse(os.path.exists(self.path))

    def test_invalid_request_does_not_consume_an_id(self):
        with self.assertRaises(ValueError):
            self.store.create(request(room="Z"))
        res = self.store.create(request())
        self.assertEqual(res["id"], "R0001")


class ConflictTests(StoreTestCase):
    def test_same_room_date_and_slot_conflicts(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second", guest="Other Person"))

    def test_conflict_stores_nothing(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second"))
        with self.assertRaises(KeyError):
            self.store.get("R0002")
        self.assertEqual(self.store.create(request(request_id="third", room="B"))["id"], "R0002")

    def test_different_room_is_not_a_conflict(self):
        self.store.create(request(request_id="a", room="A"))
        self.store.create(request(request_id="b", room="B"))

    def test_different_date_is_not_a_conflict(self):
        self.store.create(request(request_id="a", date="2026-03-10"))
        self.store.create(request(request_id="b", date="2026-03-11"))

    def test_different_slot_is_not_a_conflict(self):
        self.store.create(request(request_id="a", slot="morning"))
        self.store.create(request(request_id="b", slot="afternoon"))

    def test_conflict_is_not_raised_for_an_invalid_request(self):
        self.store.create(request(request_id="a"))
        with self.assertRaises(ValueError):
            self.store.create(request(request_id="b", guest=""))


class RetryTests(StoreTestCase):
    def test_retry_returns_original_reservation(self):
        original = self.store.create(request())
        again = self.store.create(request())
        self.assertEqual(again, original)

    def test_retry_with_different_fields_returns_original_unchanged(self):
        original = self.store.create(request())
        retry = self.store.create(
            request(room="C", date="2030-01-01", slot="afternoon", guest="Someone Else")
        )
        self.assertEqual(retry, original)

    def test_retry_stores_nothing_new(self):
        self.store.create(request())
        self.store.create(request(slot="afternoon"))  # differing retry
        with self.assertRaises(KeyError):
            self.store.get("R0002")
        self.assertEqual(self.store.create(request(request_id="other", room="B"))["id"], "R0002")

    def test_retry_does_not_raise_conflict(self):
        self.store.create(request(request_id="a"))
        self.store.create(request(request_id="b", room="B"))
        # Retry of "a" matches the room/date/slot now held by "a" itself.
        res = self.store.create(request(request_id="a"))
        self.assertEqual(res["id"], "R0001")

    def test_retry_survives_restart(self):
        original = self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request(guest="Changed")), original)


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        res = self.store.create(request())
        public = self.store.get(res["id"])
        self.assertNotIn("guest", public)
        self.assertEqual(
            public,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2026-03-10",
                "slot": "morning",
                "status": "booked",
            },
        )

    def test_get_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R9999")

    def test_get_returns_a_copy(self):
        res = self.store.create(request())
        public = self.store.get(res["id"])
        public["room"] = "C"
        self.assertEqual(self.store.get(res["id"])["room"], "A")

    def test_guest_is_not_leaked_from_file_reads_via_get(self):
        res = self.store.create(request(guest="Secret Name"))
        self.assertNotIn("Secret Name", json.dumps(self.store.get(res["id"])))


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_prior_reservations(self):
        created = self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.get(created["id"])["room"], "A")

    def test_conflict_is_enforced_after_restart(self):
        self.store.create(request())
        restarted = Store(self.path)
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="new"))

    def test_ids_continue_after_restart(self):
        self.store.create(request(request_id="a"))
        self.store.create(request(request_id="b", room="B"))
        restarted = Store(self.path)
        res = restarted.create(request(request_id="c", room="C"))
        self.assertEqual(res["id"], "R0003")

    def test_guest_is_still_stored_after_restart(self):
        created = self.store.create(request(guest="Pat Example"))
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request())["guest"], "Pat Example")
        self.assertEqual(created["guest"], "Pat Example")

    def test_file_is_valid_json_and_no_temp_files_left(self):
        self.store.create(request())
        with open(self.path, encoding="utf-8") as fh:
            json.load(fh)
        self.assertEqual(os.listdir(self._tmp.name), ["reservations.json"])

    def test_empty_store_on_new_path_starts_at_r0001(self):
        fresh = Store(os.path.join(self._tmp.name, "new.json"))
        self.assertEqual(fresh.create(request())["id"], "R0001")


if __name__ == "__main__":
    unittest.main()
