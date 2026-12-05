import json
import os
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reservations import ConflictError, Store  # noqa: E402


def request(**overrides):
    base = {
        "request_id": "req-1",
        "room": "A",
        "date": "2026-12-10",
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

    def stored_count(self):
        if not os.path.exists(self.path):
            return 0
        with open(self.path, encoding="utf-8") as fh:
            return len(json.load(fh)["reservations"])


class CreateTests(StoreTestCase):
    def test_create_returns_booked_reservation_with_guest(self):
        res = self.store.create(request())
        self.assertEqual(
            res,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2026-12-10",
                "slot": "morning",
                "guest": "Pat Example",
                "status": "booked",
            },
        )

    def test_ids_increase_in_creation_order(self):
        a = self.store.create(request(request_id="r1"))
        b = self.store.create(request(request_id="r2", room="B"))
        c = self.store.create(request(request_id="r3", room="C"))
        self.assertEqual([a["id"], b["id"], c["id"]], ["R0001", "R0002", "R0003"])

    def test_all_slots_and_rooms_accepted(self):
        i = 0
        for room in ("A", "B", "C"):
            for slot in ("morning", "afternoon"):
                i += 1
                res = self.store.create(request(request_id=f"r{i}", room=room, slot=slot))
                self.assertEqual((res["room"], res["slot"]), (room, slot))
        self.assertEqual(self.stored_count(), 6)

    def test_real_leap_day_accepted(self):
        res = self.store.create(request(date="2028-02-29"))
        self.assertEqual(res["date"], "2028-02-29")

    def test_invalid_requests_raise_value_error_and_store_nothing(self):
        bad_cases = [
            {"request_id": ""},
            {"request_id": "   "},
            {"request_id": None},
            {"guest": ""},
            {"guest": "  "},
            {"guest": 42},
            {"room": "D"},
            {"room": "a"},
            {"room": None},
            {"slot": "evening"},
            {"slot": "Morning"},
            {"date": "2026-02-30"},
            {"date": "2026-13-01"},
            {"date": "2026-1-5"},
            {"date": "20261205"},
            {"date": "2026-12-05T00:00"},
            {"date": "not-a-date"},
            {"date": 20261205},
        ]
        for overrides in bad_cases:
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    self.store.create(request(**overrides))
        self.assertEqual(self.stored_count(), 0)

    def test_missing_fields_raise_value_error(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(missing=field):
                req = request()
                del req[field]
                with self.assertRaises(ValueError):
                    self.store.create(req)
        self.assertEqual(self.stored_count(), 0)

    def test_non_dict_request_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.store.create(None)
        with self.assertRaises(ValueError):
            self.store.create(["req-1"])
        self.assertEqual(self.stored_count(), 0)


class ConflictTests(StoreTestCase):
    def test_same_room_date_slot_conflicts(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2", guest="Other Person"))
        self.assertEqual(self.stored_count(), 1)

    def test_conflict_stores_nothing_and_does_not_consume_id(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2"))
        nxt = self.store.create(request(request_id="r3", slot="afternoon"))
        self.assertEqual(nxt["id"], "R0002")

    def test_different_room_same_date_slot_is_fine(self):
        self.store.create(request(request_id="r1", room="A"))
        self.store.create(request(request_id="r2", room="B"))

    def test_different_slot_same_room_date_is_fine(self):
        self.store.create(request(request_id="r1", slot="morning"))
        self.store.create(request(request_id="r2", slot="afternoon"))

    def test_different_date_same_room_slot_is_fine(self):
        self.store.create(request(request_id="r1", date="2026-12-10"))
        self.store.create(request(request_id="r2", date="2026-12-11"))


class RetryTests(StoreTestCase):
    def test_retry_returns_original_unchanged(self):
        first = self.store.create(request())
        again = self.store.create(request())
        self.assertEqual(first, again)
        self.assertEqual(self.stored_count(), 1)

    def test_retry_with_different_fields_returns_original(self):
        first = self.store.create(request())
        again = self.store.create(
            request(room="C", date="2027-01-01", slot="afternoon", guest="Someone Else")
        )
        self.assertEqual(first, again)
        self.assertEqual(self.stored_count(), 1)

    def test_retry_is_not_a_conflict(self):
        self.store.create(request(request_id="r1"))
        again = self.store.create(request(request_id="r1"))
        self.assertEqual(again["id"], "R0001")

    def test_retry_after_restart_returns_original(self):
        first = self.store.create(request())
        again = Store(self.path).create(request(guest="Changed"))
        self.assertEqual(first, again)
        self.assertEqual(self.stored_count(), 1)

    def test_new_request_id_after_retry_gets_next_id(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r1"))
        nxt = self.store.create(request(request_id="r2", room="B"))
        self.assertEqual(nxt["id"], "R0002")


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        created = self.store.create(request())
        got = self.store.get(created["id"])
        self.assertNotIn("guest", got)
        self.assertEqual(
            got,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2026-12-10",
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

    def test_get_does_not_expose_guest_in_mutable_shared_state(self):
        created = self.store.create(request())
        got = self.store.get(created["id"])
        got["room"] = "C"
        self.assertEqual(self.store.get(created["id"])["room"], "A")


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_earlier_reservations(self):
        created = self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.get(created["id"])["room"], "A")
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="other"))

    def test_ids_continue_after_restart(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))
        restarted = Store(self.path)
        third = restarted.create(request(request_id="r3", room="C"))
        self.assertEqual(third["id"], "R0003")

    def test_store_created_before_file_exists_sees_writes_from_other_instance(self):
        reader = Store(self.path)
        created = self.store.create(request())
        self.assertEqual(reader.get(created["id"])["id"], created["id"])

    def test_missing_directory_is_created_on_first_write(self):
        nested = Store(os.path.join(self._tmp.name, "sub", "dir", "store.json"))
        created = nested.create(request())
        self.assertEqual(created["id"], "R0001")

    def test_corrupt_file_is_not_silently_overwritten(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("{not json")
        with self.assertRaises(ValueError):
            self.store.create(request())
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "{not json")

    def test_no_temp_files_left_behind(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))
        leftovers = [
            name for name in os.listdir(self._tmp.name)
            if name.endswith(".tmp")
        ]
        self.assertEqual(leftovers, [])


class ConcurrencyTests(StoreTestCase):
    def test_concurrent_conflicting_creates_book_only_one(self):
        results = []
        lock = threading.Lock()

        def attempt(i):
            try:
                Store(self.path).create(request(request_id=f"t{i}"))
                outcome = "ok"
            except ConflictError:
                outcome = "conflict"
            with lock:
                results.append(outcome)

        threads = [threading.Thread(target=attempt, args=(i,)) for i in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(results.count("ok"), 1)
        self.assertEqual(results.count("conflict"), 7)
        self.assertEqual(self.stored_count(), 1)

    def test_concurrent_distinct_creates_get_unique_ids(self):
        errors = []

        def attempt(i):
            try:
                Store(self.path).create(
                    request(request_id=f"t{i}", room="ABC"[i % 3], date=f"2027-01-{i + 1:02d}")
                )
            except Exception as exc:  # pragma: no cover - reported below
                errors.append(exc)

        threads = [threading.Thread(target=attempt, args=(i,)) for i in range(9)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        with open(self.path, encoding="utf-8") as fh:
            ids = [r["id"] for r in json.load(fh)["reservations"]]
        self.assertEqual(sorted(ids), [f"R{i:04d}" for i in range(1, 10)])


if __name__ == "__main__":
    unittest.main()
