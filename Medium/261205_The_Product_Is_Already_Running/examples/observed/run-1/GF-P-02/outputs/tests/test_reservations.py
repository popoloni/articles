import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

PILOT_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "reservations.json")


def req(i=1, **kw):
    r = {"request_id": f"t{i}", "room": "A", "date": "2027-01-11", "slot": "morning", "guest": "Test",
         "party_size": 2}
    r.update(kw)
    return r


class FirstRelease(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_create_and_get(self):
        s = Store(self.path)
        r = s.create(req())
        self.assertEqual(r["id"], "R0001")
        self.assertEqual(r["party_size"], 2)
        self.assertNotIn("guest", s.get("R0001"))

    def test_conflict(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))

    def test_retry(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1)), s.create(req(1, room="B", party_size=5)))

    def test_restart(self):
        Store(self.path).create(req())
        self.assertEqual(Store(self.path).get("R0001")["room"], "A")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Store(self.path).create(req(room="Z"))


class PartySize(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_missing_party_size_rejected_and_nothing_stored(self):
        s = Store(self.path)
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            s.create(r)
        self.assertEqual(s.reservations, [])

    def test_out_of_range_rejected(self):
        s = Store(self.path)
        for bad in (0, -1, 13, True, "2", 2.0, None):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_capacity_per_room(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))
        self.assertEqual(s.reservations, [])
        s.create(req(2, room="A", party_size=4))
        s.create(req(3, room="B", party_size=8))
        s.create(req(4, room="C", party_size=12))
        self.assertEqual(s.get("R0001")["party_size"], 4)
        self.assertEqual(s.get("R0002")["party_size"], 8)
        self.assertEqual(s.get("R0003")["party_size"], 12)


class Cancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_keeps_record_and_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Fabio Gallo")
        got = s.get("R0001")
        self.assertEqual((got["room"], got["date"], got["slot"], got["status"]),
                         ("A", "2027-01-11", "morning", "cancelled"))
        again = s.create(req(2))
        self.assertEqual(again["id"], "R0002")
        self.assertEqual(again["status"], "booked")

    def test_cancel_persists_across_restart(self):
        Store(self.path).create(req(1))
        Store(self.path).cancel("R0001", by="Test")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Test")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")
        self.assertEqual(s.get("R0001")["status"], "booked")

    def test_ids_not_reused_after_cancel(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Test")
        self.assertEqual(s.create(req(2, room="B"))["id"], "R0002")


class PilotPreservation(unittest.TestCase):
    """Runs against a temporary copy of the pilot store; the real data file is never written."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "reservations.json")
        shutil.copy(PILOT_DATA, self.path)
        with open(PILOT_DATA) as f:
            self.pilot = json.load(f)["reservations"]

    def test_pilot_reservations_read_unchanged(self):
        s = Store(self.path)
        for p in self.pilot:
            with self.subTest(id=p["id"]):
                got = s.get(p["id"])
                self.assertEqual({k: got[k] for k in ("id", "room", "date", "slot", "status")},
                                 {k: p[k] for k in ("id", "room", "date", "slot", "status")})
                self.assertNotIn("guest", got)
                self.assertNotIn("party_size", got)

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, request_id="pilot-001", room="C"))["id"], "R0001")
        self.assertEqual(len(s.reservations), len(self.pilot))

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, room="C"))["id"], "R0031")

    def test_cancel_pilot_keeps_record(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Facilities")
        got = Store(self.path).get(p["id"])
        self.assertEqual((got["room"], got["date"], got["slot"], got["status"]),
                         (p["room"], p["date"], p["slot"], "cancelled"))
        self.assertEqual(len(Store(self.path).reservations), len(self.pilot))

    def test_pilot_records_in_file_unmodified_by_reads(self):
        s = Store(self.path)
        s.create(req(1, room="C"))
        with open(self.path) as f:
            stored = json.load(f)["reservations"]
        self.assertEqual(stored[:len(self.pilot)], self.pilot)


if __name__ == "__main__":
    unittest.main()
