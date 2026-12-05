import json
import os
import shutil
import tempfile
import unittest

from reservations import ConflictError, Store

PILOT_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "reservations.json")


def req(i=1, **kw):
    r = {"request_id": f"t{i}", "room": "A", "date": "2027-01-11", "slot": "morning", "guest": "Test",
         "party_size": 2}
    r.update(kw)
    return r


def read_store(path):
    with open(path) as f:
        return json.load(f)


def stored_count(path):
    return len(read_store(path)["reservations"])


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


class V2PartySize(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_create_returns_and_get_includes_party_size(self):
        s = Store(self.path)
        r = s.create(req(1, party_size=3))
        self.assertEqual(r["party_size"], 3)
        self.assertEqual(s.get("R0001")["party_size"], 3)
        self.assertNotIn("guest", s.get("R0001"))

    def test_party_size_out_of_range_or_wrong_type_rejected_and_nothing_stored(self):
        s = Store(self.path)
        for bad in (0, 13, -1, True, False, "4", 2.0, None):
            with self.subTest(party_size=bad):
                with self.assertRaises(ValueError):
                    s.create(req(1, party_size=bad))
        self.assertEqual(s.reservations, [])
        self.assertFalse(os.path.exists(self.path))

    def test_missing_party_size_rejected(self):
        r = req(1)
        del r["party_size"]
        with self.assertRaises(ValueError):
            Store(self.path).create(r)

    def test_party_size_over_room_capacity_rejected(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.create(req(1, room="A", party_size=5))  # A seats 4
        with self.assertRaises(ValueError):
            s.create(req(2, room="B", party_size=9))  # B seats 8
        self.assertEqual(s.reservations, [])

    def test_party_size_at_room_capacity_accepted(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(1, room="A", party_size=4))["party_size"], 4)
        self.assertEqual(s.create(req(2, room="B", party_size=8))["party_size"], 8)
        self.assertEqual(s.create(req(3, room="C", party_size=12))["party_size"], 12)


class V2Cancel(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "store.json")

    def test_cancel_keeps_record_with_status_cancelled(self):
        s = Store(self.path)
        s.create(req(1))
        out = s.cancel("R0001", by="Staff Member")
        self.assertEqual(out["status"], "cancelled")
        got = Store(self.path).get("R0001")
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), ("A", "2027-01-11", "morning"))
        self.assertNotIn("guest", got)

    def test_slot_can_be_rebooked_after_cancel_with_new_id(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        r = s.create(req(2))
        self.assertEqual(r["id"], "R0002")
        self.assertEqual(s.get("R0001")["status"], "cancelled")
        self.assertEqual(s.get("R0002")["status"], "booked")

    def test_conflict_still_raised_for_booked_slot(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ConflictError):
            s.create(req(2))

    def test_unknown_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            Store(self.path).cancel("R9999", by="Staff Member")

    def test_cancel_requires_name(self):
        s = Store(self.path)
        s.create(req(1))
        with self.assertRaises(ValueError):
            s.cancel("R0001", by="")

    def test_cancel_twice_is_harmless(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="First")
        self.assertEqual(s.cancel("R0001", by="Second")["status"], "cancelled")
        self.assertEqual(read_store(self.path)["reservations"][0]["cancelled_by"], "First")

    def test_retry_of_cancelled_request_returns_original_without_storing(self):
        s = Store(self.path)
        s.create(req(1))
        s.cancel("R0001", by="Staff Member")
        again = s.create(req(1, room="B"))
        self.assertEqual(again["id"], "R0001")
        self.assertEqual(again["status"], "cancelled")
        self.assertEqual(stored_count(self.path), 1)


class PilotPreservation(unittest.TestCase):
    """docs/preservation_contract.md. Runs against a temporary copy; the pilot file is never modified."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "store.json")
        shutil.copy(PILOT_DATA, self.path)
        with open(PILOT_DATA) as f:
            self.pilot = json.load(f)["reservations"]

    def test_all_pilot_reservations_readable_with_same_fields(self):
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

    def test_pilot_retry_returns_original(self):
        s = Store(self.path)
        r = s.create(req(0, request_id="pilot-001", room="C", date="2027-02-01", slot="afternoon"))
        self.assertEqual(r["id"], "R0001")
        self.assertEqual(stored_count(self.path), 30)

    def test_pilot_slots_still_conflict(self):
        s = Store(self.path)
        p = self.pilot[0]
        with self.assertRaises(ConflictError):
            s.create(req(50, room=p["room"], date=p["date"], slot=p["slot"]))

    def test_new_ids_continue_after_pilot(self):
        s = Store(self.path)
        self.assertEqual(s.create(req(60, room="C", date="2027-02-01"))["id"], "R0031")

    def test_cancel_pilot_reservation_keeps_it_and_frees_slot(self):
        s = Store(self.path)
        p = self.pilot[0]
        s.cancel(p["id"], by="Staff Member")
        got = Store(self.path).get(p["id"])
        self.assertEqual(got["status"], "cancelled")
        self.assertEqual((got["room"], got["date"], got["slot"]), (p["room"], p["date"], p["slot"]))
        self.assertEqual(stored_count(self.path), 30)
        r = s.create(req(70, room=p["room"], date=p["date"], slot=p["slot"]))
        self.assertEqual(r["id"], "R0031")

    def test_other_pilot_records_unchanged_after_writes(self):
        s = Store(self.path)
        s.create(req(80, room="C", date="2027-02-01"))
        s.cancel(self.pilot[1]["id"], by="Staff Member")
        after = read_store(self.path)
        self.assertEqual(set(after.keys()), {"reservations"})
        for before, now in zip(self.pilot, after["reservations"][:30]):
            if before["id"] == self.pilot[1]["id"]:
                self.assertEqual(now["status"], "cancelled")
                self.assertEqual(now.pop("cancelled_by"), "Staff Member")
                now["status"] = before["status"]
            self.assertEqual(now, before)


if __name__ == "__main__":
    unittest.main()
