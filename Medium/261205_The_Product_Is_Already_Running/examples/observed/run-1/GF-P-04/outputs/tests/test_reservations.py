import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

PILOT_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "reservations.json")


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
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_party_size_returned_and_read(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(party_size=3))["party_size"], 3)
        self.assertEqual(s.get("R0001")["party_size"], 3)

    def test_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, "2", 2.0, None, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(1, party_size=bad))
        with self.assertRaises(KeyError):
            s.get("R0001")

    def test_missing_party_size_rejected(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_capacity_per_room(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(2, room="B", party_size=9))
        self.assertEqual(s.create(req(3, room="A", party_size=4))["room"], "A")
        self.assertEqual(s.create(req(4, room="B", party_size=8))["room"], "B")
        self.assertEqual(s.create(req(5, room="C", party_size=12))["room"], "C")


class Cancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_keeps_record_and_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        r = s.get("R0001")
        self.assertEqual(r["status"], "cancelled")
        self.assertEqual((r["room"], r["date"], r["slot"]), ("A", "2027-01-11", "morning"))
        again = s.create(req(2))
        self.assertEqual(again["id"], "R0002")
        self.assertEqual(again["status"], "booked")

    def test_cancel_persists_across_restart(self):
        Store(self.path).create(req(1))
        Store(self.path).cancel("R0001", by="Staff Member")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")

    def test_ids_not_reused_after_cancel(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(2, room="B"))["id"], "R0002")

    def test_retry_of_cancelled_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)

    def test_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_empty_by_rejected(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")
        self.assertEqual(s.get("R0001")["status"], "booked")


class PilotPreservation(unittest.TestCase):
    """Runs against a temporary copy of the pilot store; data/reservations.json is never written."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT_FILE, self.path)
        with open(PILOT_FILE) as f:
            self.pilot = json.load(f)["reservations"]

    def test_all_pilot_reservations_readable_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for p in self.pilot:
            with self.subTest(id=p["id"]):
                r = s.get(p["id"])
                self.assertEqual((r["id"], r["room"], r["date"], r["slot"], r["status"]),
                                 (p["id"], p["room"], p["date"], p["slot"], p["status"]))
                self.assertNotIn("guest", r)
                self.assertNotIn("party_size", r)

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        r = s.create(req(1, request_id="pilot-001", room="C", party_size=12))
        self.assertEqual(r["id"], "R0001")
        self.assertEqual(r["room"], self.pilot[0]["room"])
        self.assertEqual(len(s.reservations), 30)

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, room="C", date="2027-02-01"))["id"], "R0031")

    def test_cancel_pilot_reservation_frees_slot(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Staff Member")
        r = s.get(p["id"])
        self.assertEqual(r["status"], "cancelled")
        self.assertEqual((r["room"], r["date"], r["slot"]), (p["room"], p["date"], p["slot"]))
        booked = s.create(req(1, room=p["room"], date=p["date"], slot=p["slot"], party_size=2))
        self.assertEqual(booked["id"], "R0031")


if __name__ == "__main__":
    unittest.main()
