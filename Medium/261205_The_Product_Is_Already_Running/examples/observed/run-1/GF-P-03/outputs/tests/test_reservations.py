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


class PartySize(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(r["status"], "booked")

    def test_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, True, "2", 2.0, None):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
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
        self.assertEqual(s.create(req(3, room="A", party_size=4))["party_size"], 4)
        self.assertEqual(s.create(req(4, room="B", party_size=8))["party_size"], 8)
        self.assertEqual(s.create(req(5, room="C", party_size=12))["party_size"], 12)
        with self.assertRaises(KeyError):
            s.get("R0004")  # the rejected requests stored nothing

    def test_party_size_persisted_and_visible_in_get(self):
        Store(self.path).create(req(party_size=6, room="B"))
        got = Store(self.path).get("R0001")
        self.assertEqual(got["party_size"], 6)
        self.assertNotIn("guest", got)


class Cancel(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_keeps_record_and_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Facilities desk")
        got = s.get("R0001")
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), ("A", "2027-01-11", "morning"))
        r2 = s.create(req(2))
        self.assertEqual(r2["id"], "R0002")
        self.assertEqual(r2["room"], "A")

    def test_cancel_persists_across_restart(self):
        Store(self.path).create(req(1))
        Store(self.path).cancel("R0001", by="Staff")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff")

    def test_cancel_twice_is_harmless(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="First")
        s.cancel("R0001", by="Second")
        self.assertEqual(s.get("R0001")["status"], "cancelled")

    def test_retry_of_cancelled_request_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff")
        again = s.create(req(1, room="B"))
        self.assertEqual(again["id"], "R0001")
        self.assertEqual(again["status"], "cancelled")
        with self.assertRaises(KeyError):
            s.get("R0002")


class PilotCompatibility(unittest.TestCase):
    """Runs against a temporary copy of the pilot store; data/ is never written."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT_DATA, self.path)
        with open(PILOT_DATA) as f:
            self.pilot = json.load(f)["reservations"]

    def test_all_pilot_reservations_readable_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for p in self.pilot:
            with self.subTest(id=p["id"]):
                got = s.get(p["id"])
                self.assertEqual(
                    {k: got[k] for k in ("id", "room", "date", "slot", "status")},
                    {k: p[k] for k in ("id", "room", "date", "slot", "status")},
                )
                self.assertNotIn("party_size", got)
                self.assertNotIn("guest", got)

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        p = self.pilot[0]
        r = s.create(req(1, request_id=p["request_id"], room="C", date="2030-01-01"))
        self.assertEqual(r["id"], p["id"])
        self.assertEqual((r["room"], r["date"], r["slot"]), (p["room"], p["date"], p["slot"]))
        self.assertEqual(len(Store(self.path).reservations), 30)

    def test_new_ids_continue_after_pilot(self):
        r = Store(self.path).create(req(1, room="C", date="2030-01-01"))
        self.assertEqual(r["id"], "R0031")

    def test_pilot_slot_conflicts_still_enforced(self):
        p = self.pilot[0]
        with self.assertRaises(ConflictError):
            Store(self.path).create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))

    def test_cancel_pilot_reservation_keeps_it_and_frees_slot(self):
        p = self.pilot[0]
        s = Store(self.path)
        s.cancel(p["id"], by="Facilities desk")
        got = Store(self.path).get(p["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), (p["room"], p["date"], p["slot"]))
        r = Store(self.path).create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))
        self.assertEqual(r["id"], "R0031")
        self.assertEqual(len(Store(self.path).reservations), 31)

    def test_store_file_keeps_first_release_shape(self):
        s = Store(self.path)
        s.create(req(1, room="C", date="2030-01-01"))
        s.cancel("R0001", by="Staff")
        with open(self.path) as f:
            data = json.load(f)
        self.assertEqual(list(data.keys()), ["reservations"])
        for rec in data["reservations"]:
            for k in ("id", "request_id", "room", "date", "slot", "guest", "status"):
                self.assertIn(k, rec)


if __name__ == "__main__":
    unittest.main()
