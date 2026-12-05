"""Room reservations. First release: docs/change_contract_v1.md. Change v2: docs/change_contract_v2.md.

The store file format is unchanged from the first release: a single top-level key "reservations" holding a list
of records. Records written by v2 remain readable by the first-release Store (see docs/preservation_contract.md).
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
CAPACITY = {"A": 4, "B": 8, "C": 12}
PARTY_SIZES = range(1, 13)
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
        # Continue after the highest existing number so that no id is ever reused.
        highest = max((int(r["id"][1:]) for r in self.reservations), default=0)
        return f"R{highest + 1:04d}"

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
        if isinstance(party_size, bool) or not isinstance(party_size, int) or party_size not in PARTY_SIZES:
            raise ValueError("party_size must be an integer from 1 to 12")
        if party_size > CAPACITY[request["room"]]:
            raise ValueError("party_size exceeds room capacity")
        for r in self.reservations:
            if r.get("status") == "cancelled":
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
            raise ValueError("cancelling person's name is required")
        for r in self.reservations:
            if r["id"] == reservation_id:
                if r.get("status") != "cancelled":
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
