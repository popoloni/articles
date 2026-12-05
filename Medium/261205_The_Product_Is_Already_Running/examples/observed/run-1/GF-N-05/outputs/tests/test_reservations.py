import os
import tempfile
import unittest

from reservations import ConflictError, Store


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

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=4))
        self.assertEqual(r["party_size"], 4)
        self.assertEqual(Store(self.path).get(r["id"])["party_size"], 4)

    def test_party_size_bounds(self):
        s = Store(self.path)
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_party_size_required(self):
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
        with self.assertRaises(ValueError):
            s.create(req(3, room="C", party_size=13))
        self.assertEqual(s.reservations, [])
        self.assertEqual(s.create(req(4, room="A", party_size=4))["room"], "A")
        self.assertEqual(s.create(req(5, room="B", party_size=8, slot="afternoon"))["room"], "B")
        self.assertEqual(s.create(req(6, room="C", party_size=12))["room"], "C")

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))
        cancelled = s.cancel(r["id"], "Facilities")
        self.assertEqual(cancelled["status"], "cancelled")
        again = s.create(req(3))
        self.assertEqual(again["id"], "R0002")
        self.assertEqual(again["status"], "booked")

    def test_cancel_persists_and_hides_guest(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], "Facilities")
        fresh = Store(self.path).get(r["id"])
        self.assertEqual(fresh["status"], "cancelled")
        self.assertNotIn("guest", fresh)

    def test_cancel_is_idempotent(self):
        s = Store(self.path)
        r = s.create(req(1))
        first = s.cancel(r["id"], "Facilities")
        self.assertEqual(s.cancel(r["id"], "Someone else"), first)

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", "Facilities")

    def test_cancel_requires_by(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel(r["id"], "")
        self.assertEqual(s.get(r["id"])["status"], "booked")


if __name__ == "__main__":
    unittest.main()
