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
        s = Store(self.path)
        self.assertEqual(s.create(req(party_size=3))["party_size"], 3)
        self.assertEqual(s.get("R0001")["party_size"], 3)

    def test_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, True, 2.0, "2", None):
            with self.subTest(party_size=bad), self.assertRaises(ValueError):
                s.create(req(party_size=bad, room="C"))
        self.assertEqual(s.reservations, [])
        self.assertEqual(s.create(req(room="C", party_size=1))["id"], "R0001")

    def test_missing_party_size_rejected(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_exceeds_room_capacity_rejected_and_nothing_stored(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(party_size=5, room="A"))
        self.assertEqual(s.reservations, [])
        # the slot is still free, so a request that fits can book it
        self.assertEqual(s.create(req(party_size=4, room="A"))["id"], "R0001")

    def test_capacity_limits_per_room(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4))
        s.create(req(2, room="B", party_size=8))
        s.create(req(3, room="C", party_size=12))
        with self.assertRaises(ValueError):
            s.create(req(4, room="B", party_size=9, date="2027-01-12"))

    def test_retry_ignores_party_size_difference(self):
        s = Store(self.path)
        first = s.create(req(1, party_size=2))
        self.assertEqual(s.create(req(1, party_size=12, room="A")), first)


class Cancellation(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Dana")
        r = s.create(req(2))
        self.assertEqual(r["id"], "R0002")
        self.assertEqual(s.get("R0001")["status"], "cancelled")

    def test_cancel_records_who_and_hides_guest(self):
        s = Store(self.path)
        s.create(req(1))
        out = s.cancel("R0001", by="Dana")
        self.assertEqual(out["status"], "cancelled")
        self.assertEqual(out["cancelled_by"], "Dana")
        self.assertNotIn("guest", out)
        self.assertEqual(s.get("R0001")["cancelled_by"], "Dana")

    def test_cancel_persists_across_restart(self):
        Store(self.path).create(req(1))
        Store(self.path).cancel("R0001", by="Dana")
        s = Store(self.path)
        self.assertEqual(s.get("R0001")["status"], "cancelled")
        self.assertEqual(s.create(req(2))["id"], "R0002")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Dana")

    def test_cancel_requires_by(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")
        self.assertEqual(s.get("R0001")["status"], "booked")

    def test_cancel_twice_keeps_first_canceller(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Dana")
        s.cancel("R0001", by="Lee")
        self.assertEqual(s.get("R0001")["cancelled_by"], "Dana")

    def test_retry_of_cancelled_request_does_not_rebook(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Dana")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)


if __name__ == "__main__":
    unittest.main()
