import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reservations import ConflictError, Store  # noqa: E402


def req(**overrides):
    base = {
        "request_id": "req-1",
        "room": "A",
        "date": "2027-01-15",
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
    def test_create_returns_reservation_with_guest_and_booked_status(self):
        r = self.store.create(req())
        self.assertEqual(
            r,
            {
                "id": "R0001",
                "request_id": "req-1",
                "room": "A",
                "date": "2027-01-15",
                "slot": "morning",
                "guest": "Pat Example",
                "status": "booked",
            },
        )

    def test_ids_are_sequential_in_creation_order(self):
        a = self.store.create(req(request_id="1", room="A"))
        b = self.store.create(req(request_id="2", room="B"))
        c = self.store.create(req(request_id="3", room="C"))
        self.assertEqual([a["id"], b["id"], c["id"]], ["R0001", "R0002", "R0003"])

    def test_same_room_date_slot_conflicts(self):
        self.store.create(req(request_id="1"))
        with self.assertRaises(ConflictError):
            self.store.create(req(request_id="2", guest="Someone Else"))

    def test_conflict_stores_nothing(self):
        self.store.create(req(request_id="1"))
        with self.assertRaises(ConflictError):
            self.store.create(req(request_id="2"))
        self.assertEqual(self.store.create(req(request_id="3", room="B"))["id"], "R0002")

    def test_different_slot_same_day_room_is_allowed(self):
        self.store.create(req(request_id="1", slot="morning"))
        r = self.store.create(req(request_id="2", slot="afternoon"))
        self.assertEqual(r["slot"], "afternoon")

    def test_different_room_or_date_is_allowed(self):
        self.store.create(req(request_id="1"))
        self.store.create(req(request_id="2", room="B"))
        self.store.create(req(request_id="3", date="2027-01-16"))

    def test_retry_returns_original_even_when_fields_differ(self):
        original = self.store.create(req())
        retry = self.store.create(req(room="C", date="2030-05-05", slot="afternoon", guest="Other"))
        self.assertEqual(retry, original)
        # nothing new stored: next real booking still gets R0002
        self.assertEqual(self.store.create(req(request_id="new", room="C"))["id"], "R0002")

    def test_retry_does_not_raise_conflict(self):
        self.store.create(req())
        self.assertEqual(self.store.create(req())["id"], "R0001")

    def test_invalid_requests_raise_value_error_and_store_nothing(self):
        bad = [
            req(request_id=""),
            req(request_id="   "),
            req(request_id=None),
            req(room="D"),
            req(room=""),
            req(room=None),
            req(slot="evening"),
            req(slot=""),
            req(date="2027-1-5"),
            req(date="15-01-2027"),
            req(date="2027-02-30"),
            req(date="2027-13-01"),
            req(date="not a date"),
            req(date=None),
            req(guest=""),
            req(guest="  "),
            req(guest=None),
        ]
        for request in bad:
            with self.subTest(request=request):
                with self.assertRaises(ValueError):
                    self.store.create(request)
        self.assertEqual(self.store.create(req())["id"], "R0001")

    def test_missing_field_raises_value_error(self):
        for field in ("request_id", "room", "date", "slot", "guest"):
            request = req()
            del request[field]
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    self.store.create(request)

    def test_leap_day_is_accepted(self):
        r = self.store.create(req(date="2028-02-29"))
        self.assertEqual(r["date"], "2028-02-29")

    def test_invalid_request_with_known_request_id_raises(self):
        self.store.create(req())
        with self.assertRaises(ValueError):
            self.store.create(req(room="Z"))


class GetTests(StoreTestCase):
    def test_get_omits_guest(self):
        self.store.create(req())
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

    def test_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.store.get("R0099")


class PersistenceTests(StoreTestCase):
    def test_reservations_survive_restart(self):
        self.store.create(req(request_id="1", room="A"))
        self.store.create(req(request_id="2", room="B"))
        reopened = Store(self.path)
        self.assertEqual(reopened.get("R0002")["room"], "B")
        with self.assertRaises(ConflictError):
            reopened.create(req(request_id="3", room="A"))
        self.assertEqual(reopened.create(req(request_id="4", room="C"))["id"], "R0003")

    def test_retry_after_restart_returns_original(self):
        original = self.store.create(req())
        reopened = Store(self.path)
        self.assertEqual(reopened.create(req(room="C")), original)

    def test_get_after_restart_still_omits_guest(self):
        self.store.create(req())
        self.assertNotIn("guest", Store(self.path).get("R0001"))

    def test_store_on_new_path_starts_empty(self):
        other = Store(os.path.join(self._tmp.name, "other.json"))
        self.assertEqual(other.create(req())["id"], "R0001")

    def test_no_scratch_files_left_in_directory(self):
        self.store.create(req())
        self.assertEqual(sorted(os.listdir(self._tmp.name)), ["reservations.json"])


if __name__ == "__main__":
    unittest.main()
