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

    def test_capacity_per_room(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4))
        s.create(req(2, room="B", party_size=8))
        s.create(req(3, room="C", party_size=12))

    def test_over_room_capacity_rejected(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(party_size=5, room="A"))
        with self.assertRaises(ValueError):
            s.create(req(party_size=9, room="B"))
        self.assertEqual(s.reservations, [])

    def test_out_of_range_rejected(self):
        s = Store(self.path)
        for bad in (0, -1, 13, 2.0, "2", None, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_missing_party_size_rejected(self):
        s = Store(self.path)
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            s.create(r)
        self.assertEqual(s.reservations, [])

    def test_retry_returns_original_party_size(self):
        s = Store(self.path)
        first = s.create(req(1, party_size=2))
        self.assertEqual(s.create(req(1, party_size=3))["party_size"], first["party_size"])


class Cancel(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], by="Staff One")
        again = s.create(req(2))
        self.assertEqual(again["id"], "R0002")
        self.assertEqual(again["room"], "A")

    def test_cancel_frees_only_its_slot(self):
        s = Store(self.path)
        s.create(req(1, slot="morning"))
        s.create(req(2, slot="afternoon"))
        s.cancel("R0001", by="Staff One")
        with self.assertRaises(ConflictError):
            s.create(req(3, slot="afternoon"))

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff One")

    def test_cancel_persists_across_restart(self):
        Store(self.path).create(req())
        Store(self.path).cancel("R0001", by="Staff One")
        s = Store(self.path)
        self.assertEqual(s.get("R0001")["status"], "cancelled")
        s.create(req(2))

    def test_get_after_cancel_hides_guest(self):
        s = Store(self.path)
        s.create(req())
        r = s.cancel("R0001", by="Staff One")
        self.assertNotIn("guest", r)
        self.assertNotIn("guest", s.get("R0001"))


if __name__ == "__main__":
    unittest.main()
