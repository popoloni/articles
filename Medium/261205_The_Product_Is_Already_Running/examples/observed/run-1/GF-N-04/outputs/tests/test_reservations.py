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

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=4))
        self.assertEqual(r["party_size"], 4)
        self.assertEqual(Store(self.path).get(r["id"])["party_size"], 4)

    def test_party_size_range(self):
        s = Store(self.path)
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_party_size_must_be_present(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_party_size_within_room_capacity(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(2, room="B", party_size=9))
        self.assertEqual(s.create(req(3, room="B", party_size=8))["party_size"], 8)
        self.assertEqual(s.create(req(4, room="C", party_size=12))["party_size"], 12)
        self.assertEqual(len(s.reservations), 2)

    def test_cancel_frees_room_date_and_slot(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Dana")
        r = s.create(req(2))
        self.assertEqual(r["id"], "R0002")
        self.assertEqual(r["status"], "booked")

    def test_cancel_returns_reservation_without_guest(self):
        s = Store(self.path)
        s.create(req(1))
        r = s.cancel("R0001", by="Dana")
        self.assertEqual(r["status"], "cancelled")
        self.assertNotIn("guest", r)
        self.assertEqual(s.get("R0001")["status"], "cancelled")

    def test_cancel_persists(self):
        Store(self.path).create(req(1))
        Store(self.path).cancel("R0001", by="Dana")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")
        Store(self.path).create(req(2))

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Dana")

    def test_cancel_still_blocks_other_slots(self):
        s = Store(self.path)
        s.create(req(1))
        s.create(req(2, slot="afternoon"))
        s.cancel("R0001", by="Dana")
        with self.assertRaises(ConflictError):
            s.create(req(3, slot="afternoon"))

    def test_cancelled_request_retry_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Dana")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)


if __name__ == "__main__":
    unittest.main()
