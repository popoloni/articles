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

    def test_created_reservation_includes_party_size(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, party_size=3))["party_size"], 3)
        self.assertEqual(s.get("R0001")["party_size"], 3)

    def test_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, 2.0, "2", True, None):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(1, party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_missing_party_size_rejected(self):
        r = req(1)
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_capacity_per_room(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(2, room="B", party_size=9))
        s.create(req(3, room="A", party_size=4))
        s.create(req(4, room="B", party_size=8))
        s.create(req(5, room="C", party_size=12))
        self.assertEqual(len(s.reservations), 3)

    def test_rejected_request_does_not_block_slot(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, party_size=5))
        self.assertEqual(s.create(req(2, party_size=4))["id"], "R0001")


class Cancel(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_keeps_record_and_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        r = Store(self.path).get("R0001")
        self.assertEqual((r["status"], r["room"], r["date"], r["slot"]), ("cancelled", "A", "2027-01-11", "morning"))
        self.assertNotIn("guest", r)
        self.assertEqual(s.create(req(2))["id"], "R0002")

    def test_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_retry_of_cancelled_request_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)

    def test_ids_not_reused_after_cancel(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(2, room="B"))["id"], "R0002")


class Pilot(unittest.TestCase):
    """docs/preservation_contract.md. Works on a temp copy; the pilot data file is never written."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT_FILE, self.path)
        with open(PILOT_FILE) as f:
            self.pilot = json.load(f)["reservations"]

    def test_pilot_reservations_readable_unchanged(self):
        s = Store(self.path)
        for p in self.pilot:
            with self.subTest(id=p["id"]):
                r = s.get(p["id"])
                self.assertEqual({k: r[k] for k in ("id", "room", "date", "slot", "status")},
                                 {k: p[k] for k in ("id", "room", "date", "slot", "status")})
                self.assertNotIn("party_size", r)
                self.assertNotIn("guest", r)

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        r = s.create(req(1, request_id="pilot-001", room="B", date="2027-02-01"))
        self.assertEqual(r["id"], "R0001")
        self.assertEqual(r["room"], "A")

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, date="2027-03-01"))["id"], "R0031")

    def test_pilot_slots_still_conflict(self):
        s = Store(self.path)
        p = self.pilot[0]
        with self.assertRaises(ConflictError):
            s.create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))

    def test_cancel_pilot_reservation_keeps_record(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Staff Member")
        r = Store(self.path).get(p["id"])
        self.assertEqual(r["status"], "cancelled")
        self.assertEqual((r["room"], r["date"], r["slot"]), (p["room"], p["date"], p["slot"]))
        self.assertEqual(len(Store(self.path).reservations), len(self.pilot))

    def test_file_layout_is_first_release_compatible(self):
        s = Store(self.path)
        s.create(req(1, date="2027-03-01"))
        s.cancel("R0002", by="Staff Member")
        with open(self.path) as f:
            data = json.load(f)
        self.assertEqual(list(data), ["reservations"])
        for r in data["reservations"][:30]:
            self.assertNotIn("party_size", r)


if __name__ == "__main__":
    unittest.main()
