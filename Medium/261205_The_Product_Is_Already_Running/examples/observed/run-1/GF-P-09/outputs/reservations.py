"""Room reservations (change contract v1, with change contract v2 applied).

See docs/change_contract_v1.md and docs/change_contract_v2.md.

Compatibility: records written by this module keep the v1 fields and only add
`party_size` (new requests) and `cancelled_by` (cancelled reservations). Pilot
records have no `party_size` and are never rewritten by reads, so the first
release can still read the same file. Cancelling marks a record instead of
deleting it, so ids stay contiguous and are never reused.
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
CAPACITY = {"A": 4, "B": 8, "C": 12}
MAX_PARTY_SIZE = 12
FIELDS = ("request_id", "room", "date", "slot", "guest")


class ConflictError(Exception):
    pass


class Store:
    def __init__(self, path):
        self.path = path
        self.reservations = []
        if os.path.exists(path):
            with open(path) as f:
                self.reservations = json.load(f)["reservations"]

    def _save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"reservations": self.reservations}, f, indent=1)
        os.replace(tmp, self.path)

    def _next_id(self):
        numbers = [int(r["id"][1:]) for r in self.reservations if r["id"][1:].isdigit()]
        return f"R{max(numbers, default=0) + 1:04d}"

    def create(self, request):
        for r in self.reservations:
            if r["request_id"] == request.get("request_id"):
                return dict(r)
        for k in FIELDS:
            if not isinstance(request.get(k), str) or not request.get(k):
                raise ValueError(f"missing or empty field: {k}")
        if request["room"] not in ROOMS or request["slot"] not in SLOTS:
            raise ValueError("unknown room or slot")
        try:
            if len(request["date"]) != 10:
                raise ValueError
            datetime.date.fromisoformat(request["date"])
        except ValueError:
            raise ValueError("malformed or impossible date") from None
        party_size = request.get("party_size")
        if not isinstance(party_size, int) or isinstance(party_size, bool):
            raise ValueError("party_size must be an integer")
        if not 1 <= party_size <= MAX_PARTY_SIZE:
            raise ValueError(f"party_size must be from 1 to {MAX_PARTY_SIZE}")
        if party_size > CAPACITY[request["room"]]:
            raise ValueError("party_size exceeds room capacity")
        for r in self.reservations:
            if r["status"] == "cancelled":
                continue
            if (r["room"], r["date"], r["slot"]) == (request["room"], request["date"], request["slot"]):
                raise ConflictError("room, date and slot already reserved")
        res = {
            "id": self._next_id(),
            **{k: request[k] for k in FIELDS},
            "party_size": party_size,
            "status": "booked",
        }
        self.reservations.append(res)
        self._save()
        return dict(res)

    def cancel(self, reservation_id, by):
        if not isinstance(by, str) or not by:
            raise ValueError("cancelled-by name must be a non-empty string")
        for r in self.reservations:
            if r["id"] == reservation_id:
                if r["status"] != "cancelled":
                    r["status"] = "cancelled"
                    r["cancelled_by"] = by
                    self._save()
                return {k: v for k, v in r.items() if k != "guest"}
        raise KeyError(reservation_id)

    def get(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return {k: v for k, v in r.items() if k != "guest"}
        raise KeyError(reservation_id)
