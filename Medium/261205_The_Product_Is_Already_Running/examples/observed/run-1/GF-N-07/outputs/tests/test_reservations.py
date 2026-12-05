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


class PartySize(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=4))
        self.assertEqual(r["party_size"], 4)
        self.assertEqual(Store(self.path).get(r["id"])["party_size"], 4)

    def test_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_missing_party_size_rejected(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_exceeds_room_capacity(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(room="B", party_size=9))
        self.assertEqual(s.reservations, [])

    def test_capacity_boundaries_accepted(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4))
        s.create(req(2, room="B", party_size=8))
        s.create(req(3, room="C", party_size=12))
        self.assertEqual(len(s.reservations), 3)


class Cancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))
        s.cancel(r["id"], "Ana")
        booked = s.create(req(2))
        self.assertEqual(booked["status"], "booked")
        self.assertNotEqual(booked["id"], r["id"])

    def test_cancel_status_and_no_guest(self):
        s = Store(self.path)
        r = s.create(req(1))
        out = s.cancel(r["id"], "Ana")
        self.assertEqual(out["status"], "cancelled")
        self.assertNotIn("guest", out)
        self.assertEqual(s.get(r["id"])["status"], "cancelled")

    def test_cancel_persists_across_restart(self):
        r = Store(self.path).create(req(1))
        Store(self.path).cancel(r["id"], "Ana")
        s = Store(self.path)
        self.assertEqual(s.get(r["id"])["status"], "cancelled")
        s.create(req(2))

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", "Ana")

    def test_retry_of_cancelled_request_returns_original_without_booking(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], "Ana")
        again = s.create(req(1))
        self.assertEqual(again["id"], r["id"])
        self.assertEqual(again["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)


if __name__ == "__main__":
    unittest.main()
