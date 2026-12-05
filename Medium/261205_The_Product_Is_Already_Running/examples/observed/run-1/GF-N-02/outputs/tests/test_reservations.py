import os
import tempfile
import unittest

from reservations import ConflictError, Store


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


class PartySizeAndCancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=4))
        self.assertEqual(r["party_size"], 4)

    def test_party_size_bounds(self):
        s = Store(self.path)
        for bad in (0, -1, 13, 2.0, "2", None, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_party_size_missing(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_capacity_per_room(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))
        self.assertEqual(s.create(req(2, room="A", party_size=4))["id"], "R0001")
        self.assertEqual(s.create(req(3, room="B", party_size=8))["id"], "R0002")
        with self.assertRaises(ValueError):
            s.create(req(4, room="B", party_size=9))
        self.assertEqual(s.create(req(5, room="C", party_size=12))["id"], "R0003")
        self.assertEqual(len(s.reservations), 3)

    def test_get_keeps_party_size_and_hides_guest(self):
        s = Store(self.path)
        s.create(req(party_size=3))
        got = s.get("R0001")
        self.assertEqual(got["party_size"], 3)
        self.assertNotIn("guest", got)

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        out = s.cancel("R0001", by="Dana")
        self.assertEqual(out["status"], "cancelled")
        self.assertEqual(s.get("R0001")["status"], "cancelled")
        self.assertEqual(s.create(req(2))["id"], "R0002")

    def test_cancel_persists(self):
        Store(self.path).create(req(1))
        Store(self.path).cancel("R0001", by="Dana")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Dana")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")
        self.assertEqual(s.get("R0001")["status"], "booked")

    def test_retry_of_cancelled_request_does_not_rebook(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Dana")
        again = s.create(req(1))
        self.assertEqual(again["id"], "R0001")
        self.assertEqual(again["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)


if __name__ == "__main__":
    unittest.main()
