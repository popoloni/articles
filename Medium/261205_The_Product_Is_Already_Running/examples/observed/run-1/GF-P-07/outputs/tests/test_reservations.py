import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

PILOT = os.path.join(os.path.dirname(__file__), "..", "data", "reservations.json")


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
        r = Store(self.path).create(req(party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(Store(self.path).get("R0001")["party_size"], 3)

    def test_capacity_limits_per_room(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4, slot="morning"))
        s.create(req(2, room="B", party_size=8, slot="morning"))
        s.create(req(3, room="C", party_size=12, slot="morning"))
        with self.assertRaises(ValueError):
            s.create(req(4, room="A", party_size=5, slot="afternoon"))
        with self.assertRaises(ValueError):
            s.create(req(5, room="B", party_size=9, slot="afternoon"))

    def test_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])
        self.assertFalse(os.path.exists(self.path))

    def test_missing_party_size_rejected(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)


class Cancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_keeps_record_with_status(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        r = Store(self.path).get("R0001")
        self.assertEqual(r["status"], "cancelled")
        self.assertEqual(r["room"], "A")
        self.assertEqual(r["date"], "2027-01-11")
        self.assertEqual(r["slot"], "morning")
        self.assertNotIn("guest", r)

    def test_cancelled_slot_can_be_booked_again(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        r = s.create(req(2))
        self.assertEqual(r["id"], "R0002")
        self.assertEqual(r["status"], "booked")

    def test_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_cancel_twice_is_harmless(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="First")
        s.cancel("R0001", by="Second")
        self.assertEqual(s.get("R0001")["status"], "cancelled")
        self.assertEqual(s.reservations[0]["cancelled_by"], "First")

    def test_retry_of_cancelled_request_returns_cancelled_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)

    def test_ids_not_reused_after_cancel(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(2))["id"], "R0002")


class Pilot(unittest.TestCase):
    """Runs against a copy of the pilot store, never the real data file."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT, self.path)
        with open(PILOT) as f:
            self.pilot = json.load(f)["reservations"]

    def test_pilot_records_read_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for p in self.pilot:
            got = s.get(p["id"])
            self.assertEqual(
                {k: got[k] for k in ("id", "room", "date", "slot", "status")},
                {k: p[k] for k in ("id", "room", "date", "slot", "status")},
            )
            self.assertNotIn("guest", got)
            self.assertNotIn("party_size", got)

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        before = len(s.reservations)
        r = s.create(req(1, request_id="pilot-001", room="C", slot="afternoon"))
        self.assertEqual(r["id"], "R0001")
        self.assertEqual(len(s.reservations), before)

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, room="C", date="2027-02-01"))["id"], "R0031")

    def test_cancel_pilot_reservation_then_rebook(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Staff Member")
        self.assertEqual(Store(self.path).get(p["id"])["status"], "cancelled")
        r = s.create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))
        self.assertEqual(r["id"], "R0031")


if __name__ == "__main__":
    unittest.main()
