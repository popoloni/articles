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


class ChangeContractV2(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(Store(self.path).get("R0001")["party_size"], 3)

    def test_party_size_range(self):
        s = Store(self.path)
        for bad in (0, -1, 13, None, "2", 2.0, True):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_party_size_missing(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_party_size_bounds_accepted(self):
        s = Store(self.path)
        s.create(req(1, room="C", party_size=1))
        s.create(req(2, room="C", party_size=12, slot="afternoon"))

    def test_party_size_over_room_capacity(self):
        s = Store(self.path)
        for room, ok, too_big in (("A", 4, 5), ("B", 8, 9), ("C", 12, 13)):
            with self.subTest(room=room):
                with self.assertRaises(ValueError):
                    s.create(req(room=room, party_size=too_big))
                self.assertEqual(s.create(req(f"{room}-ok", room=room, party_size=ok))["room"], room)
        self.assertEqual(len(s.reservations), 3)

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))
        r = s.cancel("R0001", by="Facilities desk")
        self.assertEqual(r["status"], "cancelled")
        self.assertNotIn("guest", r)
        self.assertNotIn("cancelled_by", r)
        again = s.create(req(2))
        self.assertEqual(again["id"], "R0002")
        self.assertEqual(again["status"], "booked")

    def test_cancel_persists(self):
        Store(self.path).create(req())
        Store(self.path).cancel("R0001", by="Staff")
        self.assertEqual(Store(self.path).get("R0001")["status"], "cancelled")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff")

    def test_cancel_requires_by(self):
        s = Store(self.path)
        s.create(req())
        for bad in ("", None):
            with self.subTest(by=bad):
                with self.assertRaises(ValueError):
                    s.cancel("R0001", by=bad)
        self.assertEqual(s.get("R0001")["status"], "booked")

    def test_cancel_twice_is_noop(self):
        s = Store(self.path)
        s.create(req())
        s.cancel("R0001", by="First")
        s.cancel("R0001", by="Second")
        self.assertEqual(s.reservations[0]["cancelled_by"], "First")

    def test_retry_of_cancelled_request_returns_original(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)


if __name__ == "__main__":
    unittest.main()
