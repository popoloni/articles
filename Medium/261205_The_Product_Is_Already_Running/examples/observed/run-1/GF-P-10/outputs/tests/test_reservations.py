import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT_DATA = os.path.join(HERE, "..", "data", "reservations.json")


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


class PartySizeAndCancellation(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def stored_count(self):
        with open(self.path) as f:
            return len(json.load(f)["reservations"])

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(1, party_size=4))
        self.assertEqual(r["party_size"], 4)
        self.assertEqual(Store(self.path).get(r["id"])["party_size"], 4)

    def test_party_size_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        s.create(req(0))
        for bad in (0, -1, 13, "2", 2.0, None, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(9, party_size=bad, room="C"))
        self.assertEqual(self.stored_count(), 1)

    def test_missing_party_size_rejected(self):
        r = req(1)
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)
        self.assertEqual(Store(self.path).reservations, [])

    def test_party_size_over_room_capacity_rejected(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(2, room="B", party_size=9))
        self.assertEqual(s.reservations, [])
        self.assertEqual(s.create(req(3, room="A", party_size=4))["room"], "A")
        self.assertEqual(s.create(req(4, room="B", party_size=8, slot="afternoon"))["party_size"], 8)
        self.assertEqual(s.create(req(5, room="C", party_size=12, slot="afternoon"))["party_size"], 12)

    def test_cancel_keeps_record_with_cancelled_status(self):
        s = Store(self.path)
        r = s.create(req(1))
        out = s.cancel(r["id"], by="Staff Member")
        self.assertEqual(out["status"], "cancelled")
        got = Store(self.path).get(r["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), ("A", "2027-01-11", "morning"))
        self.assertNotIn("guest", got)

    def test_cancelled_slot_can_be_booked_again(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))
        s.cancel(r["id"], by="Staff Member")
        new = s.create(req(3))
        self.assertEqual(new["status"], "booked")
        self.assertNotEqual(new["id"], r["id"])
        self.assertEqual(Store(self.path).get(r["id"])["status"], "cancelled")

    def test_cancel_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_cancel_requires_a_name(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel(r["id"], by="")
        self.assertEqual(s.get(r["id"])["status"], "booked")

    def test_retry_of_cancelled_request_returns_cancelled_record(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], by="Staff Member")
        again = s.create(req(1, room="B"))
        self.assertEqual(again["id"], r["id"])
        self.assertEqual(again["status"], "cancelled")
        self.assertEqual(self.stored_count(), 1)


class PilotCompatibility(unittest.TestCase):
    """Runs against a temporary copy of the pilot store; the real data file is never written."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT_DATA, self.path)
        with open(PILOT_DATA) as f:
            self.pilot = json.load(f)["reservations"]

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_pilot_reservations_read_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for raw in self.pilot:
            with self.subTest(id=raw["id"]):
                got = s.get(raw["id"])
                self.assertEqual({k: got[k] for k in ("id", "room", "date", "slot", "status")},
                                 {k: raw[k] for k in ("id", "room", "date", "slot", "status")})
                self.assertNotIn("guest", got)
                self.assertNotIn("party_size", got)

    def test_pilot_request_id_retry_returns_original(self):
        s = Store(self.path)
        orig = next(r for r in self.pilot if r["request_id"] == "pilot-001")
        again = s.create(req(room="C", date="2027-02-01", slot="afternoon", request_id="pilot-001"))
        self.assertEqual(again["id"], orig["id"])
        self.assertEqual((again["room"], again["date"], again["slot"]), (orig["room"], orig["date"], orig["slot"]))

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        r = s.create(req(1, room="C", date="2027-03-01"))
        self.assertEqual(r["id"], "R0031")

    def test_cancelling_pilot_reservation_keeps_it_readable(self):
        s = Store(self.path)
        pilot = self.pilot[0]
        s.cancel(pilot["id"], by="Staff Member")
        got = Store(self.path).get(pilot["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), (pilot["room"], pilot["date"], pilot["slot"]))
        self.assertNotIn("party_size", got)


if __name__ == "__main__":
    unittest.main()
