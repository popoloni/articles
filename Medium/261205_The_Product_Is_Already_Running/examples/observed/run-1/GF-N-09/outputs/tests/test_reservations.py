import os
import tempfile
import unittest

from reservations import ConflictError, Store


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
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def assertNothingStored(self, s):
        self.assertEqual(s.reservations, [])
        self.assertFalse(os.path.exists(self.path))

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(Store(self.path).get("R0001")["party_size"], 3)

    def test_party_size_bounds(self):
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                s = Store(self.path)
                kw = {} if bad is None else {"party_size": bad}
                r = req(**kw)
                if bad is None:
                    del r["party_size"]
                with self.assertRaises(ValueError):
                    s.create(r)
                self.assertNothingStored(s)

    def test_party_size_bounds_inclusive(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, room="C", party_size=1))["party_size"], 1)
        self.assertEqual(s.create(req(2, room="C", slot="afternoon", party_size=12))["party_size"], 12)

    def test_party_size_exceeds_room_capacity(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(room="B", party_size=9))
        self.assertNothingStored(s)
        self.assertEqual(s.create(req(3, room="A", party_size=4))["party_size"], 4)
        self.assertEqual(s.create(req(4, room="B", party_size=8))["party_size"], 8)

    def test_invalid_party_size_does_not_block_slot(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, party_size=99))
        self.assertEqual(s.create(req(2))["id"], "R0001")

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))
        s.cancel("R0001", by="Facilities desk")
        r = s.create(req(2))
        self.assertEqual(r["id"], "R0002")
        self.assertEqual(r["status"], "booked")

    def test_cancel_status_and_persistence(self):
        s = Store(self.path)
        s.create(req(1))
        cancelled = s.cancel("R0001", by="Facilities desk")
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertNotIn("guest", cancelled)
        again = Store(self.path).get("R0001")
        self.assertEqual(again["status"], "cancelled")
        self.assertEqual(again["cancelled_by"], "Facilities desk")

    def test_cancel_unknown_id(self):
        s = Store(self.path)
        with self.assertRaises(KeyError):
            s.cancel("R9999", by="Facilities desk")
        self.assertNothingStored(s)

    def test_cancel_twice_keeps_first_canceller(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="First")
        s.cancel("R0001", by="Second")
        self.assertEqual(Store(self.path).get("R0001")["cancelled_by"], "First")


if __name__ == "__main__":
    unittest.main()
