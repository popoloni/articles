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
        r = Store(self.path).create(req(party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(Store(self.path).get(r["id"])["party_size"], 3)

    def test_party_size_bounds(self):
        s = Store(self.path)
        for bad in (0, -1, 13, 1.0, "2", True, None):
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
        for room, ok, too_big in (("A", 4, 5), ("B", 8, 9), ("C", 12, 13)):
            with self.subTest(room=room):
                s.create(req(i=room + str(ok), room=room, party_size=ok))
                with self.assertRaises(ValueError):
                    s.create(req(i=room + str(too_big), room=room, party_size=too_big))
        self.assertEqual(len(s.reservations), 3)

    def test_cancel_frees_slot(self):
        s = Store(self.path)
        first = s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))
        cancelled = s.cancel(first["id"], "Ops Desk")
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(s.create(req(2))["id"], "R0002")

    def test_cancel_persists_and_hides_names(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], "Ops Desk")
        view = Store(self.path).get(r["id"])
        self.assertEqual(view["status"], "cancelled")
        self.assertNotIn("guest", view)
        self.assertNotIn("cancelled_by", view)

    def test_cancel_twice_is_harmless(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], "Ops Desk")
        self.assertEqual(s.cancel(r["id"], "Someone Else")["status"], "cancelled")
        self.assertEqual(s.reservations[0]["cancelled_by"], "Ops Desk")

    def test_cancel_unknown_id(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", "Ops Desk")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel(r["id"], "")
        self.assertEqual(s.get(r["id"])["status"], "booked")


if __name__ == "__main__":
    unittest.main()
