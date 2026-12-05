import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import reservations  # noqa: E402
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

    def stored_reservations(self):
        with open(self.path, encoding="utf-8") as fh:
            return json.load(fh)["reservations"]


class CreateTests(StoreTestCase):
    def test_create_returns_full_reservation_with_booked_status(self):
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

    def test_ids_increase_in_creation_order(self):
        ids = [
            self.store.create(request(request_id=f"r{i}", room=room, slot=slot))["id"]
            for i, (room, slot) in enumerate([("A", "morning"), ("B", "morning"), ("C", "afternoon")])
        ]
        self.assertEqual(ids, ["R0001", "R0002", "R0003"])

    def test_ids_are_not_reused_after_a_rejected_request(self):
        self.store.create(request(request_id="ok-1"))
        with self.assertRaises(ValueError):
            self.store.create(request(request_id="bad", room="Z"))
        second = self.store.create(request(request_id="ok-2", room="B"))
        self.assertEqual(second["id"], "R0002")

    def test_different_slot_or_date_or_room_does_not_conflict(self):
        self.store.create(request(request_id="a"))
        self.store.create(request(request_id="b", slot="afternoon"))
        self.store.create(request(request_id="c", date="2027-03-16"))
        self.store.create(request(request_id="d", room="B"))
        self.assertEqual(len(self.stored_reservations()), 4)

    def test_same_room_date_and_slot_conflicts_and_stores_nothing(self):
        self.store.create(request(request_id="first", guest="First"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second", guest="Second"))
        stored = self.stored_reservations()
        self.assertEqual(len(stored), 1)
        self.assertEqual(stored[0]["request_id"], "first")

    def test_conflict_does_not_consume_request_id(self):
        self.store.create(request(request_id="first"))
        with self.assertRaises(ConflictError):
            self.store.create(request(request_id="second"))
        # "second" was never stored, so it can be retried for a free slot.
        res = self.store.create(request(request_id="second", slot="afternoon"))
        self.assertEqual(res["request_id"], "second")
        self.assertEqual(res["id"], "R0002")

    def test_invalid_requests_raise_value_error_and_store_nothing(self):
        bad_requests = [
            request(request_id=""),
            request(request_id="   "),
            request(request_id=None),
            request(room=""),
            request(room="D"),
            request(room="a"),
            request(slot="evening"),
            request(slot=None),
            request(date="2027-02-30"),
            request(date="2027-13-01"),
            request(date="2027-3-5"),
            request(date="20270315"),
            request(date="15/03/2027"),
            request(date="2027-03-15T10:00"),
            request(date=None),
            request(guest=""),
            request(guest="  "),
            request(guest=None),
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

    def test_leap_day_is_accepted_only_in_leap_years(self):
        self.assertEqual(self.store.create(request(request_id="l1", date="2028-02-29"))["date"], "2028-02-29")
        with self.assertRaises(ValueError):
            self.store.create(request(request_id="l2", date="2027-02-29"))


class RetryTests(StoreTestCase):
    def test_retry_returns_original_reservation(self):
        original = self.store.create(request())
        again = self.store.create(request())
        self.assertEqual(again, original)
        self.assertEqual(len(self.stored_reservations()), 1)

    def test_retry_with_different_fields_returns_original_unchanged(self):
        original = self.store.create(request())
        retry = self.store.create(
            request(room="C", date="2030-01-01", slot="afternoon", guest="Someone Else")
        )
        self.assertEqual(retry, original)
        self.assertEqual(len(self.stored_reservations()), 1)

    def test_retry_is_not_a_conflict_even_when_slot_is_taken_by_another_request(self):
        self.store.create(request(request_id="first"))
        # "second" never created; a retry of "first" must still just return it.
        retry = self.store.create(request(request_id="first", guest="Other"))
        self.assertEqual(retry["id"], "R0001")
        self.assertEqual(retry["guest"], "Pat Example")

    def test_retry_with_invalid_fields_returns_original(self):
        original = self.store.create(request())
        self.assertEqual(self.store.create(request(room="Q", date="nope")), original)

    def test_returned_reservation_is_a_copy(self):
        res = self.store.create(request())
        res["status"] = "cancelled"
        self.assertEqual(self.store.get("R0001")["status"], "booked")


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
                "date": "2027-03-15",
                "slot": "morning",
                "status": "booked",
            },
        )

    def test_get_unknown_id_raises_key_error(self):
        self.store.create(request())
        with self.assertRaises(KeyError):
            self.store.get("R0002")
        with self.assertRaises(KeyError):
            self.store.get("nope")

    def test_get_on_empty_store_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R0001")

    def test_guest_is_not_leaked_into_stored_public_view_of_other_reads(self):
        self.store.create(request())
        self.store.get("R0001")
        # Reading must not strip the guest from persisted data.
        self.assertEqual(self.stored_reservations()[0]["guest"], "Pat Example")


class PersistenceTests(StoreTestCase):
    def test_new_store_on_same_path_sees_earlier_reservations(self):
        self.store.create(request())
        restarted = Store(self.path)
        self.assertEqual(restarted.get("R0001")["room"], "A")
        self.assertEqual(restarted.create(request(request_id="req-2", room="B"))["id"], "R0002")

    def test_restarted_store_enforces_conflicts_and_retries(self):
        self.store.create(request())
        restarted = Store(self.path)
        with self.assertRaises(ConflictError):
            restarted.create(request(request_id="other"))
        self.assertEqual(restarted.create(request())["id"], "R0001")

    def test_restarted_store_continues_id_sequence_after_many(self):
        for i in range(5):
            self.store.create(request(request_id=f"r{i}", room="A", date=f"2027-03-{10 + i:02d}"))
        restarted = Store(self.path)
        self.assertEqual(restarted.create(request(request_id="r5", date="2027-04-01"))["id"], "R0006")

    def test_store_file_is_json_and_store_is_created_lazily(self):
        self.assertFalse(os.path.exists(self.path))
        self.store.create(request())
        self.assertTrue(os.path.exists(self.path))
        with open(self.path, encoding="utf-8") as fh:
            json.load(fh)

    def test_no_temp_files_left_behind(self):
        self.store.create(request())
        self.store.create(request(request_id="r2", room="B"))
        leftovers = [n for n in os.listdir(self._tmp.name) if n.endswith(".tmp")]
        self.assertEqual(leftovers, [])

    def test_two_store_instances_on_same_path_do_not_lose_updates(self):
        other = Store(self.path)
        self.store.create(request(request_id="a", room="A"))
        other.create(request(request_id="b", room="B"))
        self.assertEqual(self.store.create(request(request_id="c", room="C"))["id"], "R0003")
        self.assertEqual(len(self.stored_reservations()), 3)


if __name__ == "__main__":
    unittest.main()
