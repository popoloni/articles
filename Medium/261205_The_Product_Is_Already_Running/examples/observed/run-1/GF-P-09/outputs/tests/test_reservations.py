import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT_DATA = os.path.join(HERE, "..", "data", "reservations.json")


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


def tmp_store_path():
    return os.path.join(tempfile.mkdtemp(), "store.json")


def copy_of_pilot_store():
    path = tmp_store_path()
    shutil.copy(PILOT_DATA, path)
    return path


class FirstRelease(unittest.TestCase):
    def setUp(self):
        self.path = tmp_store_path()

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
        self.path = tmp_store_path()

    def test_create_returns_party_size(self):
        r = Store(self.path).create(req(party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(Store(self.path).get(r["id"])["party_size"], 3)

    def test_party_size_out_of_range_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, -1, 13, True, "2", None, 2.0):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(party_size=bad))
        self.assertEqual(s.reservations, [])

    def test_party_size_missing_rejected(self):
        r = req()
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_party_size_over_room_capacity_rejected(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(room="A", party_size=5))
        with self.assertRaises(ValueError):
            s.create(req(room="B", party_size=9))
        self.assertEqual(s.reservations, [])

    def test_capacity_limits_are_inclusive(self):
        s = Store(self.path)
        s.create(req(1, room="A", party_size=4))
        s.create(req(2, room="B", party_size=8))
        s.create(req(3, room="C", party_size=12))
        self.assertEqual(len(s.reservations), 3)

    def test_cancel_frees_room_date_and_slot(self):
        s = Store(self.path)
        r = s.create(req(1))
        cancelled = s.cancel(r["id"], by="Staff Member")
        self.assertEqual(cancelled["status"], "cancelled")
        again = s.create(req(2))
        self.assertEqual(again["id"], "R0002")

    def test_cancel_keeps_record_and_survives_restart(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], by="Staff Member")
        got = Store(self.path).get(r["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), ("A", "2027-01-11", "morning"))

    def test_cancelled_request_id_retry_returns_original(self):
        s = Store(self.path)
        r = s.create(req(1))
        s.cancel(r["id"], by="Staff Member")
        self.assertEqual(s.create(req(1))["status"], "cancelled")
        self.assertEqual(len(s.reservations), 1)

    def test_ids_not_reused_after_cancel(self):
        s = Store(self.path)
        first = s.create(req(1))
        s.cancel(first["id"], by="Staff Member")
        second = s.create(req(2))
        self.assertEqual(second["id"], "R0002")

    def test_cancel_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        r = s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel(r["id"], by="")
        self.assertEqual(s.get(r["id"])["status"], "booked")

    def test_cancel_does_not_expose_guest(self):
        s = Store(self.path)
        r = s.create(req(1))
        self.assertNotIn("guest", s.cancel(r["id"], by="Staff Member"))


class PilotPreservation(unittest.TestCase):
    """Preservation contract for change v2 (docs/preservation_contract.md)."""

    @classmethod
    def setUpClass(cls):
        with open(PILOT_DATA) as f:
            cls.pilot = json.load(f)["reservations"]

    def setUp(self):
        self.path = copy_of_pilot_store()

    def test_pilot_reservations_read_unchanged(self):
        s = Store(self.path)
        self.assertEqual(len(self.pilot), 30)
        for p in self.pilot:
            with self.subTest(id=p["id"]):
                got = s.get(p["id"])
                self.assertEqual(
                    {k: got[k] for k in ("id", "room", "date", "slot", "status")},
                    {k: p[k] for k in ("id", "room", "date", "slot", "status")},
                )
                self.assertNotIn("guest", got)
                self.assertNotIn("party_size", got)

    def test_pilot_records_not_rewritten_by_reads_or_new_bookings(self):
        s = Store(self.path)
        s.create(req(1))
        stored = {r["id"]: r for r in Store(self.path).reservations if r["id"].startswith("R")}
        for p in self.pilot:
            self.assertEqual(stored[p["id"]], p)

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        original = next(p for p in self.pilot if p["request_id"] == "pilot-001")
        got = s.create(req(request_id="pilot-001", room="C", date="2030-01-01", party_size=1))
        self.assertEqual(got["id"], original["id"])
        self.assertEqual(got["room"], original["room"])
        self.assertEqual(len(Store(self.path).reservations), 30)

    def test_new_ids_continue_after_pilot(self):
        r = Store(self.path).create(req(1))
        self.assertEqual(r["id"], "R0031")

    def test_pilot_slot_conflicts_still_enforced(self):
        p = self.pilot[0]
        with self.assertRaises(ConflictError):
            Store(self.path).create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))

    def test_cancel_pilot_keeps_record_and_frees_slot(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Staff Member")
        got = Store(self.path).get(p["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), (p["room"], p["date"], p["slot"]))
        self.assertEqual(len(Store(self.path).reservations), 30)
        r = Store(self.path).create(req(1, room=p["room"], date=p["date"], slot=p["slot"]))
        self.assertEqual(r["id"], "R0031")

    def test_store_written_by_v2_has_first_release_fields(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        with open(self.path) as f:
            records = json.load(f)["reservations"]
        for r in records:
            for k in ("id", "request_id", "room", "date", "slot", "guest", "status"):
                self.assertIn(k, r)


if __name__ == "__main__":
    unittest.main()
