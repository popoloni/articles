import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

PILOT_DATA = os.path.join(os.path.dirname(__file__), "..", "data", "reservations.json")


def req(i=1, **kw):
    r = {"request_id": f"t{i}", "room": "A", "date": "2027-01-11", "slot": "morning", "guest": "Test", "party_size": 2}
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
        self.s = Store(self.path)

    def test_create_returns_party_size(self):
        self.assertEqual(self.s.create(req(1, party_size=4))["party_size"], 4)
        self.assertEqual(self.s.get("R0001")["party_size"], 4)

    def test_capacity_per_room(self):
        self.s.create(req(1, room="A", party_size=4))
        self.s.create(req(2, room="B", party_size=8))
        self.s.create(req(3, room="C", party_size=12))
        with self.assertRaises(ValueError):
            self.s.create(req(4, room="A", party_size=5))
        with self.assertRaises(ValueError):
            self.s.create(req(5, room="B", party_size=9))

    def test_out_of_range_or_missing(self):
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    self.s.create(req(1, party_size=bad))
        r = req(1)
        del r["party_size"]
        with self.assertRaises(ValueError):
            self.s.create(r)
        self.assertEqual(self.s.reservations, [])

    def test_rejected_request_stores_nothing(self):
        with self.assertRaises(ValueError):
            self.s.create(req(1, party_size=5, room="A"))
        self.assertEqual(self.s.reservations, [])
        self.assertEqual(Store(self.path).reservations, [])


class Cancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")
        self.s = Store(self.path)
        self.s.create(req(1))

    def test_cancel_keeps_record_as_cancelled(self):
        self.s.cancel("R0001", by="Staff Member")
        r = Store(self.path).get("R0001")
        self.assertEqual(r["status"], "cancelled")
        self.assertEqual((r["room"], r["date"], r["slot"]), ("A", "2027-01-11", "morning"))

    def test_cancelled_slot_can_be_booked_again(self):
        self.s.cancel("R0001", by="Staff Member")
        self.assertEqual(self.s.create(req(2))["id"], "R0002")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            self.s.cancel("R9999", by="Staff Member")

    def test_cancel_requires_by(self):
        with self.assertRaises(ValueError):
            self.s.cancel("R0001", by="")
        self.assertEqual(self.s.get("R0001")["status"], "booked")

    def test_retry_of_cancelled_request_returns_original(self):
        self.s.cancel("R0001", by="Staff Member")
        self.assertEqual(self.s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(self.s.reservations), 1)

    def test_ids_not_reused_after_cancel(self):
        self.s.cancel("R0001", by="Staff Member")
        self.assertEqual(self.s.create(req(2))["id"], "R0002")


class PilotData(unittest.TestCase):
    """Runs against a temp copy so the real pilot file is never written."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT_DATA, self.path)
        with open(PILOT_DATA) as f:
            self.pilot = json.load(f)["reservations"]

    def test_pilot_records_readable_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for p in self.pilot:
            with self.subTest(id=p["id"]):
                r = s.get(p["id"])
                self.assertEqual({k: r[k] for k in ("id", "room", "date", "slot", "status")},
                                 {k: p[k] for k in ("id", "room", "date", "slot", "status")})
                self.assertNotIn("guest", r)
                self.assertNotIn("party_size", r)

    def test_pilot_record_can_be_cancelled_and_slot_rebooked(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Staff Member")
        self.assertEqual(Store(self.path).get(p["id"])["status"], "cancelled")
        r = s.create(req(99, room=p["room"], date=p["date"], slot=p["slot"]))
        self.assertEqual(r["id"], "R0031")

    def test_pilot_request_retry_returns_original(self):
        p = self.pilot[0]
        r = Store(self.path).create(req(99, request_id=p["request_id"], room="C"))
        self.assertEqual(r["id"], p["id"])
        self.assertNotIn("party_size", r)

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(99))["id"], "R0031")
        self.assertEqual(Store(self.path).create(req(100, date="2027-01-12"))["id"], "R0032")

    def test_v2_file_keeps_v1_format(self):
        Store(self.path).create(req(99, party_size=3))
        with open(self.path) as f:
            data = json.load(f)
        self.assertEqual(list(data), ["reservations"])
        self.assertEqual(data["reservations"][-1]["status"], "booked")


if __name__ == "__main__":
    unittest.main()
