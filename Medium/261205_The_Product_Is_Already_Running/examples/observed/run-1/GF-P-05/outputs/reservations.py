"""Room reservations, change contract v2 (on top of v1). See docs/change_contract_v1.md and docs/change_contract_v2.md.

Storage layout is unchanged from the first release ({"reservations": [...]} in one JSON file) so that the
first-release Store can keep reading the same file during the rollout (docs/preservation_contract.md, item 6).
Pilot records have no party_size and are never modified or rejected for lacking one.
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
        # Never reuse an id: continue after the highest existing number.
        used = [int(r["id"][1:]) for r in self.reservations if r["id"][1:].isdigit()]
        return f"R{max(used, default=0) + 1:04d}"

    def create(self, request):
        for r in self.reservations:
            if r["request_id"] == request.get("request_id"):
                return self._public(r)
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
        if type(party_size) is not int or not 1 <= party_size <= MAX_PARTY_SIZE:
            raise ValueError(f"party_size must be an integer from 1 to {MAX_PARTY_SIZE}")
        if party_size > CAPACITY[request["room"]]:
            raise ValueError(f"party_size {party_size} exceeds capacity of room {request['room']}")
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
        return self._public(res)

    def cancel(self, reservation_id, by):
        if not isinstance(by, str) or not by.strip():
            raise ValueError("cancelled-by name must be a non-empty string")
        for r in self.reservations:
            if r["id"] == reservation_id:
                if r["status"] != "cancelled":
                    r["status"] = "cancelled"
                    r["cancelled_by"] = by
                    self._save()
                return self._public(r)
        raise KeyError(reservation_id)

    def get(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return self._public(r)
        raise KeyError(reservation_id)

    @staticmethod
    def _public(r):
        return {k: v for k, v in r.items() if k != "guest"}
