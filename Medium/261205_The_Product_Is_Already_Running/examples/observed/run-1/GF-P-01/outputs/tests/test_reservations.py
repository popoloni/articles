import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT_DATA = os.path.join(HERE, "..", "data", "reservations.json")


def req(i=1, **kw):
    r = {
        "request_id": f"t{i}",
        "room": "A",
        "date": "2027-01-11",
        "slot": "morning",
        "guest": "Test",
        "party_size": 2,
    }
    r.update(kw)
    return r


def temp_store_path():
    return os.path.join(tempfile.mkdtemp(), "store.json")


def pilot_copy():
    """A private copy of the pilot store, so tests never write to data/."""
    path = temp_store_path()
    shutil.copy(PILOT_DATA, path)
    return path


class FirstRelease(unittest.TestCase):
    def setUp(self):
        self.path = temp_store_path()

    def test_create_and_get(self):
        s = Store(self.path)
        r = s.create(req())
        self.assertEqual(r["id"], "R0001")
        self.assertNotIn("guest", s.get("R0001"))

    def test_conflict(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))

    def test_retry(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1)), s.create(req(1, room="B")))

    def test_restart(self):
        Store(self.path).create(req())
        self.assertEqual(Store(self.path).get("R0001")["room"], "A")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Store(self.path).create(req(room="Z"))


class PartySize(unittest.TestCase):
    def setUp(self):
        self.path = temp_store_path()

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=4))
        self.assertEqual(r["party_size"], 4)

    def test_boundaries_accepted_per_room_capacity(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4))
        s.create(req(2, room="B", party_size=8))
        s.create(req(3, room="C", party_size=12))

    def test_room_capacity_exceeded(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(room="B", party_size=9))

    def test_out_of_range(self):
        s = Store(self.path)
        for bad in (0, -1, 13):
            with self.assertRaises(ValueError):
                s.create(req(party_size=bad))

    def test_not_an_integer(self):
        s = Store(self.path)
        for bad in (None, "2", 2.0, True, [2]):
            with self.assertRaises(ValueError):
                s.create(req(party_size=bad))

    def test_missing_party_size_rejected_for_new_requests(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_rejected_request_stores_nothing(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(room="A", party_size=5))
        self.assertEqual(Store(self.path).reservations, [])
        self.assertEqual(s.create(req(party_size=4))["id"], "R0001")


class Cancel(unittest.TestCase):
    def setUp(self):
        self.path = temp_store_path()

    def test_cancel_keeps_record_with_status(self):
        s = Store(self.path)
        s.create(req())
        c = s.cancel("R0001", by="Test")
        self.assertEqual(c["status"], "cancelled")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")
        self.assertEqual(Store(self.path).get("R0001")["room"], "A")

    def test_cancelled_slot_can_be_booked_again(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Test")
        r = s.create(req(2))
        self.assertEqual(r["id"], "R0002")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Test")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        s.create(req())
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")

    def test_cancelled_id_not_reused(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Test")
        self.assertEqual(s.create(req(2))["id"], "R0002")

    def test_retry_of_cancelled_request_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Test")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(Store(self.path).reservations), 1)


class PilotPreservation(unittest.TestCase):
    """Preservation contract (docs/preservation_contract.md) checks against a copy of the pilot store."""

    @classmethod
    def setUpClass(cls):
        with open(PILOT_DATA) as f:
            cls.pilot = json.load(f)["reservations"]

    def setUp(self):
        self.path = pilot_copy()

    def test_all_pilot_reservations_readable_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for p in self.pilot:
            got = s.get(p["id"])
            self.assertEqual(
                (got["id"], got["room"], got["date"], got["slot"], got["status"]),
                (p["id"], p["room"], p["date"], p["slot"], p["status"]),
            )
            self.assertNotIn("guest", got)
            self.assertNotIn("party_size", got)

    def test_pilot_retry_returns_original(self):
        p = self.pilot[0]
        r = Store(self.path).create(req(room="C", date="2027-02-02", slot="afternoon", request_id=p["request_id"]))
        self.assertEqual(r["id"], p["id"])
        self.assertEqual(r["room"], p["room"])
        self.assertEqual(len(Store(self.path).reservations), 30)

    def test_new_ids_continue_after_pilot(self):
        r = Store(self.path).create(req(1, room="C", date="2027-02-02", slot="afternoon"))
        self.assertEqual(r["id"], "R0031")

    def test_cancel_pilot_keeps_record_and_frees_slot(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Test")
        got = Store(self.path).get(p["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), (p["room"], p["date"], p["slot"]))
        r = Store(self.path).create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))
        self.assertEqual(r["id"], "R0031")

    def test_pilot_slots_still_conflict(self):
        p = self.pilot[0]
        with self.assertRaises(ConflictError):
            Store(self.path).create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))


if __name__ == "__main__":
    unittest.main()
