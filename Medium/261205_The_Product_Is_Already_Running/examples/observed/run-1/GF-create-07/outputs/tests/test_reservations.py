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
        "date": "2026-12-10",
        "slot": "morning",
        "guest": "Alex Example",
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
        r = self.store.create(request())
        self.assertEqual(
            r,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2026-12-10",
                "slot": "morning",
                "guest": "Alex Example",
                "status": "booked",
            },
        )

    def test_ids_increase_in_creation_order(self):
        a = self.store.create(request(request_id="r1", room="A"))
        b = self.store.create(request(request_id="r2", room="B"))
        c = self.store.create(request(request_id="r3", room="C"))
        self.assertEqual([a["id"], b["id"], c["id"]], ["R0001", "R0002", "R0003"])

    def test_afternoon_and_morning_are_separate_slots(self):
        self.store.create(request(request_id="r1", slot="morning"))
        r = self.store.create(request(request_id="r2", slot="afternoon"))
        self.assertEqual(r["slot"], "afternoon")

    def test_same_slot_on_other_date_or_room_is_allowed(self):
        self.store.create(request(request_id="r1"))
        self.store.create(request(request_id="r2", room="B"))
        self.store.create(request(request_id="r3", date="2026-12-11"))
        self.assertEqual(self.store.get("R0003")["status"], "booked")

    def test_returned_dict_is_a_copy(self):
        r = self.store.create(request())
        r["room"] = "C"
        self.assertEqual(self.store.get("R0001")["room"], "A")


class ValidationTests(StoreTestCase):
    def assert_invalid(self, **overrides):
        with self.assertRaises(ValueError):
            self.store.create(request(**overrides))
        self.assertFalse(os.path.exists(self.path))

    def test_empty_or_blank_text_fields_are_rejected(self):
        for field in ("request_id", "guest"):
            for value in ("", "   "):
                with self.subTest(field=field, value=value):
                    self.assert_invalid(**{field: value})

    def test_non_string_text_fields_are_rejected(self):
        self.assert_invalid(request_id=None)
        self.assert_invalid(guest=42)

    def test_unknown_room_is_rejected(self):
        self.assert_invalid(room="D")
        self.assert_invalid(room="a")

    def test_unknown_slot_is_rejected(self):
        self.assert_invalid(slot="evening")
        self.assert_invalid(slot="Morning")

    def test_malformed_dates_are_rejected(self):
        for value in ("2026-12-1", "12-10-2026", "2026/12/10", "2026-12-10T00:00", "tomorrow", "", None, 20261210):
            with self.subTest(date=value):
                self.assert_invalid(date=value)

    def test_impossible_dates_are_rejected(self):
        for value in ("2026-02-29", "2026-13-01", "2026-00-10", "2026-12-32"):
            with self.subTest(date=value):
                self.assert_invalid(date=value)

    def test_leap_day_in_leap_year_is_accepted(self):
        r = self.store.create(request(date="2028-02-29"))
        self.assertEqual(r["date"], "2028-02-29")

    def test_missing_fields_are_rejected(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            with self.subTest(field=field):
                data = request()
                del data[field]
                with self.assertRaises(ValueError):
                    self.store.create(data)

    def test_non_dict_request_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.create(None)
        with self.assertRaises(ValueError):
            self.store.create("req")

    def test_invalid_request_stores_nothing(self):
        with self.assertRaises(ValueError):
            self.store.create(request(room="Z"))
        self.assertFalse(os.path.exists(self.path))
        with self.assertRaises(KeyError):
            self.store.get("R0001")


class ConflictTests(StoreTestCase):
    def test_same_room_date_and_slot_conflicts(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2", guest="Someone Else"))

    def test_conflict_stores_nothing(self):
        self.store.create(request(request_id="r1"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="r2"))
        with self.assertRaises(KeyError):
            self.store.get("R0002")
        self.assertEqual(self.store.create(request(request_id="r3", room="B"))["id"], "R0002")

    def test_conflict_error_is_an_exception(self):
        self.assertTrue(issubclass(ConflictError, Exception))


class RetryTests(StoreTestCase):
    def test_retry_returns_original_unchanged(self):
        first = self.store.create(request(request_id="same"))
        again = self.store.create(request(request_id="same"))
        self.assertEqual(first, again)

    def test_retry_with_different_fields_returns_original(self):
        first = self.store.create(request(request_id="same"))
        again = self.store.create(
            request(request_id="same", room="C", date="2027-01-05", slot="afternoon", guest="Other")
        )
        self.assertEqual(again, first)
        self.assertEqual(again["room"], "A")
        self.assertEqual(again["guest"], "Alex Example")

    def test_retry_stores_nothing_new(self):
        self.store.create(request(request_id="same"))
        self.store.create(request(request_id="same", room="B"))
        self.store.create(request(request_id="next", room="B"))
        self.assertEqual(self.store.get("R0002")["request_id"], "next")
        with self.assertRaises(KeyError):
            self.store.get("R0003")

    def test_retry_does_not_raise_conflict(self):
        self.store.create(request(request_id="first"))
        # Same room/date/slot but a request_id that is already used: returns original.
        again = self.store.create(request(request_id="first"))
        self.assertEqual(again["id"], "R0001")


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        self.store.create(request())
        r = self.store.get("R0001")
        self.assertNotIn("guest", r)
        self.assertEqual(
            r,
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
        with self.assertRaises(KeyError):
            self.store.get("R9999")

    def test_get_on_empty_store_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R0001")

    def test_guest_is_not_leaked_in_get_output_on_retry(self):
        self.store.create(request(request_id="same"))
        self.assertNotIn("guest", self.store.get("R0001"))


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_earlier_reservations(self):
        self.store.create(request(request_id="r1"))
        restarted = Store(self.path)
        self.assertEqual(restarted.get("R0001")["room"], "A")
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="r2"))

    def test_ids_continue_after_restart(self):
        self.store.create(request(request_id="r1", room="A"))
        self.store.create(request(request_id="r2", room="B"))
        restarted = Store(self.path)
        r = restarted.create(request(request_id="r3", room="C"))
        self.assertEqual(r["id"], "R0003")

    def test_retry_after_restart_returns_original(self):
        original = self.store.create(request(request_id="r1"))
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request(request_id="r1", room="C")), original)

    def test_two_store_objects_share_state(self):
        other = Store(self.path)
        self.store.create(request(request_id="r1"))
        self.assertEqual(other.create(request(request_id="r2", room="B"))["id"], "R0002")
        self.assertEqual(self.store.get("R0002")["room"], "B")

    def test_file_contains_guest_for_storage_but_no_temp_files_remain(self):
        self.store.create(request())
        with open(self.path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["reservations"][0]["guest"], "Alex Example")
        self.assertEqual(os.listdir(self._tmp.name), ["reservations.json"])


if __name__ == "__main__":
    unittest.main()
