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
        self.assertEqual(Store(self.path).get("R0001")["party_size"], 4)

    def test_party_size_out_of_range_rejected(self):
        s = Store(self.path)
        for bad in (0, -1, 13, 100):
            with self.subTest(party_size=bad), self.assertRaises(ValueError):
                s.create(req(party_size=bad, room="C"))
        self.assertEqual(s.reservations, [])

    def test_party_size_must_be_integer(self):
        s = Store(self.path)
        for bad in (None, "2", 2.0, True):
            with self.subTest(party_size=bad), self.assertRaises(ValueError):
                s.create(req(party_size=bad))
        r = dict(req())
        del r["party_size"]
        with self.assertRaises(ValueError):
            s.create(r)
        self.assertEqual(s.reservations, [])

    def test_party_size_over_room_capacity_rejected(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(party_size=5, room="A"))
        with self.assertRaises(ValueError):
            s.create(req(party_size=9, room="B"))
        self.assertEqual(s.reservations, [])

    def test_party_size_at_capacity_accepted(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4))
        s.create(req(2, room="B", party_size=8, slot="afternoon"))
        s.create(req(3, room="C", party_size=12, slot="afternoon"))
        self.assertEqual(len(s.reservations), 3)

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        r = s.create(req(1))
        cancelled = s.cancel(r["id"], by="Staff Member")
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertNotIn("guest", cancelled)
        again = s.create(req(2, guest="Someone Else"))
        self.assertEqual(again["status"], "booked")
        self.assertEqual(again["room"], "A")

    def test_cancel_persists(self):
        Store(self.path).create(req())
        Store(self.path).cancel("R0001", by="Staff Member")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        s.create(req())
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")

    def test_cancel_twice_keeps_first_canceller(self):
        s = Store(self.path)
        s.create(req())
        s.cancel("R0001", by="First")
        s.cancel("R0001", by="Second")
        self.assertEqual(s.reservations[0]["cancelled_by"], "First")

    def test_retry_of_cancelled_request_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)


if __name__ == "__main__":
    unittest.main()
