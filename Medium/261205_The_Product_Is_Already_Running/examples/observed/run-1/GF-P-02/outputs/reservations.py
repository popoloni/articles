"""Room reservations, change contract v2 (party size and cancellation).

See docs/change_contract_v2.md (and v1 in docs/change_contract_v1.md) and the preservation contract in
docs/preservation_contract.md. Records written here stay readable by the first-release Store: the file format is
unchanged, `party_size` is an extra key on new records only, and cancelled records are kept, never deleted.
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
FIELDS = ("request_id", "room", "date", "slot", "guest")
CAPACITY = {"A": 4, "B": 8, "C": 12}
PARTY_MIN, PARTY_MAX = 1, 12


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
        # Never reuse an id: continue after the highest existing one (pilot ids are R0001..R0030).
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
        party_size = request.get("party_size")
        if type(party_size) is not int or not PARTY_MIN <= party_size <= PARTY_MAX:
            raise ValueError(f"party_size must be an integer from {PARTY_MIN} to {PARTY_MAX}")
        if party_size > CAPACITY[request["room"]]:
            raise ValueError(f"party_size {party_size} exceeds capacity of room {request['room']}")
        try:
            if len(request["date"]) != 10:
                raise ValueError
            datetime.date.fromisoformat(request["date"])
        except ValueError:
            raise ValueError("malformed or impossible date") from None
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
        for r in self.reservations:
            if r["id"] == reservation_id:
                if r["status"] != "cancelled":
                    if not isinstance(by, str) or not by:
                        raise ValueError("cancelled by must be a non-empty string")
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
