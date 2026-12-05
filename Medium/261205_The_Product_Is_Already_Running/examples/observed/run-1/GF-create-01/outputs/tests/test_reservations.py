import json
import os
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from reservations import ConflictError, Store  # noqa: E402


def request(**overrides):
    base = {
        "request_id": "req-1",
        "room": "A",
        "date": "2027-01-15",
        "slot": "morning",
        "guest": "Dana Example",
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
    def test_create_returns_booked_reservation_with_guest(self):
        result = self.store.create(request())
        self.assertEqual(
            result,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
                "slot": "morning",
                "guest": "Dana Example",
                "status": "booked",
            },
        )

    def test_ids_are_sequential_in_creation_order(self):
        first = self.store.create(request(request_id="a", room="A"))
        second = self.store.create(request(request_id="b", room="B"))
        third = self.store.create(request(request_id="c", room="C"))
        self.assertEqual([first["id"], second["id"], third["id"]], ["R0001", "R0002", "R0003"])

    def test_each_room_date_slot_combination_is_independent(self):
        self.store.create(request(request_id="1", room="A", slot="morning"))
        self.store.create(request(request_id="2", room="A", slot="afternoon"))
        self.store.create(request(request_id="3", room="B", slot="morning"))
        self.store.create(request(request_id="4", room="A", slot="morning", date="2027-01-16"))
        self.assertEqual(self.store.get("R0004")["status"], "booked")

    def test_valid_leap_day_is_accepted(self):
        result = self.store.create(request(date="2028-02-29"))
        self.assertEqual(result["date"], "2028-02-29")


class ValidationTests(StoreTestCase):
    def assert_rejected(self, **overrides):
        bad = request(**overrides)
        with self.assertRaises(ValueError):
            self.store.create(bad)
        self.assertFalse(os.path.exists(self.path), "nothing may be stored on invalid input")

    def test_missing_fields_rejected(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(field=field):
                bad = request()
                del bad[field]
                with self.assertRaises(ValueError):
                    self.store.create(bad)
        self.assertFalse(os.path.exists(self.path))

    def test_empty_or_blank_strings_rejected(self):
        for field in ("request_id", "guest"):
            for value in ("", "   "):
                with self.subTest(field=field, value=value):
                    self.assert_rejected(**{field: value})

    def test_non_string_fields_rejected(self):
        self.assert_rejected(guest=None)
        self.assert_rejected(request_id=42)

    def test_unknown_room_rejected(self):
        for room in ("D", "a", "", None):
            with self.subTest(room=room):
                self.assert_rejected(room=room)

    def test_unknown_slot_rejected(self):
        for slot in ("evening", "Morning", "", None):
            with self.subTest(slot=slot):
                self.assert_rejected(slot=slot)

    def test_malformed_dates_rejected(self):
        for date in ("2027-1-5", "15-01-2027", "2027/01/15", "20270115", "2027-01-15T00:00", "", None):
            with self.subTest(date=date):
                self.assert_rejected(date=date)

    def test_impossible_dates_rejected(self):
        for date in ("2027-02-29", "2027-13-01", "2027-00-10", "2027-04-31", "2027-01-00"):
            with self.subTest(date=date):
                self.assert_rejected(date=date)

    def test_non_dict_request_rejected(self):
        with self.assertRaises(ValueError):
            self.store.create(None)
        with self.assertRaises(ValueError):
            self.store.create("req-1")
        self.assertFalse(os.path.exists(self.path))


class ConflictTests(StoreTestCase):
    def test_same_room_date_slot_conflicts(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second", guest="Other Person"))

    def test_conflict_stores_nothing(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second"))
        with open(self.path, encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(len(data["reservations"]), 1)
        with self.assertRaises(KeyError):
            self.store.get("R0002")

    def test_conflict_does_not_consume_an_id(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second"))
        third = self.store.create(request(request_id="third", slot="afternoon"))
        self.assertEqual(third["id"], "R0002")

    def test_conflict_is_not_a_value_error(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError) as ctx:
            self.store.create(request(request_id="second"))
        self.assertNotIsInstance(ctx.exception, ValueError)


class RetryTests(StoreTestCase):
    def test_same_request_id_returns_original_unchanged(self):
        original = self.store.create(request(request_id="retry"))
        again = self.store.create(request(request_id="retry"))
        self.assertEqual(again, original)

    def test_retry_with_different_fields_returns_original(self):
        original = self.store.create(request(request_id="retry", room="A", guest="Dana Example"))
        again = self.store.create(request(request_id="retry", room="C", date="2027-03-03", slot="afternoon", guest="Someone Else"))
        self.assertEqual(again, original)
        self.assertEqual(self.store.get(original["id"])["room"], "A")

    def test_retry_stores_nothing_new(self):
        self.store.create(request(request_id="retry"))
        self.store.create(request(request_id="retry"))
        with open(self.path, encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(len(data["reservations"]), 1)

    def test_retry_does_not_raise_conflict(self):
        self.store.create(request(request_id="retry"))
        # Same room/date/slot, same request_id: a retry, not a conflict.
        self.store.create(request(request_id="retry"))

    def test_new_request_id_for_same_slot_still_conflicts_after_retry(self):
        self.store.create(request(request_id="retry"))
        self.store.create(request(request_id="retry"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="other"))


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        created = self.store.create(request())
        result = self.store.get(created["id"])
        self.assertNotIn("guest", result)
        self.assertEqual(
            result,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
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

    def test_get_does_not_leak_guest_in_persisted_file_reads(self):
        created = self.store.create(request(guest="Secret Name"))
        self.assertNotIn("guest", self.store.get(created["id"]))
        self.assertNotIn("guest", {k: v for k, v in self.store.get(created["id"]).items()})

    def test_returned_dicts_are_not_internal_state(self):
        created = self.store.create(request())
        created["status"] = "cancelled"
        self.assertEqual(self.store.get(created["id"])["status"], "booked")


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_earlier_reservations(self):
        created = self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.get(created["id"])["room"], "A")

    def test_restarted_store_continues_id_sequence(self):
        self.store.create(request(request_id="a", room="A"))
        self.store.create(request(request_id="b", room="B"))
        restarted = Store(self.path)
        third = restarted.create(request(request_id="c", room="C"))
        self.assertEqual(third["id"], "R0003")

    def test_restarted_store_enforces_conflicts(self):
        self.store.create(request(request_id="a"))
        restarted = Store(self.path)
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="b"))

    def test_restarted_store_honours_retries(self):
        original = self.store.create(request(request_id="a"))
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request(request_id="a", guest="Changed")), original)

    def test_two_store_instances_on_same_path_do_not_double_book(self):
        other = Store(self.path)
        self.store.create(request(request_id="a"))
        with self.assertRaises(ConflictError):
            other.create(request(request_id="b"))
        self.assertEqual(other.create(request(request_id="c", room="B"))["id"], "R0002")

    def test_concurrent_creates_for_same_slot_yield_one_booking(self):
        stores = [Store(self.path) for _ in range(8)]
        results = {"ok": 0, "conflict": 0, "other": []}
        results_lock = threading.Lock()

        def attempt(store, index):
            try:
                store.create(request(request_id=f"race-{index}"))
                outcome = "ok"
            except ConflictError:
                outcome = "conflict"
            except Exception as exc:  # pragma: no cover - reported below
                with results_lock:
                    results["other"].append(repr(exc))
                return
            with results_lock:
                results[outcome] += 1

        threads = [threading.Thread(target=attempt, args=(s, i)) for i, s in enumerate(stores)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(results["other"], [])
        self.assertEqual(results["ok"], 1)
        self.assertEqual(results["conflict"], 7)

    def test_file_is_json_with_reservations_list(self):
        self.store.create(request())
        with open(self.path, encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertIn("reservations", data)
        self.assertEqual(data["reservations"][0]["id"], "R0001")


if __name__ == "__main__":
    unittest.main()
