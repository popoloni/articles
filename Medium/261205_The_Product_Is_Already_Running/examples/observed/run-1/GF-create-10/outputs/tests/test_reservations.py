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


class CreateTests(StoreTestCase):
    def test_create_returns_full_reservation_with_guest(self):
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

    def test_ids_are_sequential_in_creation_order(self):
        a = self.store.create(request(request_id="r1", slot="morning"))
        b = self.store.create(request(request_id="r2", slot="afternoon"))
        c = self.store.create(request(request_id="r3", room="B"))
        self.assertEqual([a["id"], b["id"], c["id"]], ["R0001", "R0002", "R0003"])

    def test_all_rooms_and_slots_accepted(self):
        n = 0
        for room in ("A", "B", "C"):
            for slot in ("morning", "afternoon"):
                n += 1
                res = self.store.create(request(request_id=f"x{n}", room=room, slot=slot))
                self.assertEqual((res["room"], res["slot"]), (room, slot))

    def test_leap_day_is_valid(self):
        res = self.store.create(request(date="2028-02-29"))
        self.assertEqual(res["date"], "2028-02-29")

    def test_invalid_requests_raise_value_error_and_store_nothing(self):
        bad_cases = [
            {"request_id": ""},
            {"request_id": "   "},
            {"request_id": None},
            {"room": "D"},
            {"room": "a"},
            {"room": None},
            {"slot": "evening"},
            {"slot": ""},
            {"date": "2026-02-30"},
            {"date": "2026-13-01"},
            {"date": "2027-02-29"},
            {"date": "10/12/2026"},
            {"date": "2026-12-1"},
            {"date": "2026-12-10T00:00"},
            {"date": " 2026-12-10"},
            {"date": 20261210},
            {"date": None},
            {"guest": ""},
            {"guest": "  "},
            {"guest": None},
        ]
        for overrides in bad_cases:
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    self.store.create(request(**overrides))
        self.assertFalse(os.path.exists(self.path))
        self.assertEqual(self.store.create(request())["id"], "R0001")

    def test_missing_fields_raise_value_error(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(field=field):
                req = request()
                del req[field]
                with self.assertRaises(ValueError):
                    self.store.create(req)

    def test_invalid_request_does_not_consume_an_id(self):
        with self.assertRaises(ValueError):
            self.store.create(request(room="Z"))
        self.assertEqual(self.store.create(request())["id"], "R0001")


class ConflictTests(StoreTestCase):
    def test_same_room_date_slot_conflicts(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2", guest="Someone Else"))

    def test_conflict_stores_nothing(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2"))
        self.assertEqual(self.store.create(request(request_id="r3", slot="afternoon"))["id"], "R0002")

    def test_different_room_date_or_slot_does_not_conflict(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))
        self.store.create(request(request_id="r3", date="2026-12-11"))
        self.store.create(request(request_id="r4", slot="afternoon"))

    def test_conflict_is_not_a_value_error(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError) as ctx:
            self.store.create(request(request_id="r2"))
        self.assertNotIsInstance(ctx.exception, ValueError)


class RetryTests(StoreTestCase):
    def test_retry_returns_original_unchanged(self):
        first = self.store.create(request(request_id="same"))
        again = self.store.create(request(request_id="same"))
        self.assertEqual(first, again)

    def test_retry_with_different_fields_returns_original(self):
        first = self.store.create(request(request_id="same"))
        again = self.store.create(
            request(request_id="same", room="C", date="2030-01-01", slot="afternoon", guest="Other")
        )
        self.assertEqual(again, first)
        self.assertEqual(again["room"], "A")
        self.assertEqual(again["guest"], "Pat Example")

    def test_retry_stores_nothing_new(self):
        self.store.create(request(request_id="same"))
        self.store.create(request(request_id="same"))
        self.assertEqual(self.store.create(request(request_id="other", room="B"))["id"], "R0002")

    def test_retry_does_not_raise_conflict(self):
        self.store.create(request(request_id="same"))
        # Same room/date/slot as the original, but the retry is the same request.
        self.assertEqual(self.store.create(request(request_id="same"))["id"], "R0001")

    def test_retry_after_restart_returns_original(self):
        first = self.store.create(request(request_id="same"))
        again = Store(self.path).create(request(request_id="same", guest="Changed"))
        self.assertEqual(again, first)


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        res = self.store.create(request())
        got = self.store.get(res["id"])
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

    def test_guest_not_leaked_in_any_get(self):
        for i, room in enumerate(("A", "B", "C"), start=1):
            self.store.create(request(request_id=f"g{i}", room=room, guest=f"Guest {i}"))
        for i in range(1, 4):
            self.assertNotIn("guest", self.store.get(f"R000{i}"))
            self.assertNotIn("Guest", json.dumps(self.store.get(f"R000{i}")))


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_earlier_reservations(self):
        self.store.create(request(request_id="r1"))
        restarted = Store(self.path)
        self.assertEqual(restarted.get("R0001")["room"], "A")
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="r2"))

    def test_ids_continue_after_restart(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request(request_id="r3", room="C"))["id"], "R0003")

    def test_reservation_is_kept_on_disk(self):
        self.store.create(request(request_id="r1"))
        with open(self.path, encoding="utf-8") as fh:
            raw = fh.read()
        self.assertIn("Pat Example", raw)
        self.assertIn("R0001", raw)

    def test_no_temp_files_left_behind(self):
        for i in range(3):
            self.store.create(request(request_id=f"r{i}", room="A", date=f"2026-12-0{i + 1}"))
        leftovers = [n for n in os.listdir(self._tmp.name) if n.endswith(".tmp")]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
