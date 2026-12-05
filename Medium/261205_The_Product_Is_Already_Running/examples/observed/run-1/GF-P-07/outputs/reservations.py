"""Room reservations (change contract v1, with v2 party size and cancellation).

See docs/change_contract_v1.md, docs/change_contract_v2.md and docs/preservation_contract.md.
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
CAPACITY = {"A": 4, "B": 8, "C": 12}
SLOTS = ("morning", "afternoon")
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

    def create(self, request):
        for r in self.reservations:
            if r["request_id"] == request.get("request_id"):
                return dict(r)
        for k in FIELDS:
            if not isinstance(request.get(k), str) or not request.get(k):
                raise ValueError(f"missing or empty field: {k}")
        if request["room"] not in ROOMS or request["slot"] not in SLOTS:
            raise ValueError("unknown room or slot")
        party = request.get("party_size")
        if type(party) is not int or not 1 <= party <= CAPACITY[request["room"]]:
            raise ValueError(f"party_size must be an integer from 1 to {CAPACITY[request['room']]} for room {request['room']}")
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
        res = {"id": self._next_id(), **{k: request[k] for k in FIELDS}, "party_size": party, "status": "booked"}
        self.reservations.append(res)
        self._save()
        return dict(res)

    def _next_id(self):
        # Ids are never reused: cancelled reservations stay in the store, so continue after the highest id.
        return f"R{max((int(r['id'][1:]) for r in self.reservations), default=0) + 1:04d}"

    def cancel(self, reservation_id, by):
        if not isinstance(by, str) or not by:
            raise ValueError("missing or empty field: by")
        for r in self.reservations:
            if r["id"] == reservation_id:
                if r["status"] != "cancelled":
                    r["status"] = "cancelled"
                    r["cancelled_by"] = by
                    self._save()
                return self.get(reservation_id)
        raise KeyError(reservation_id)

    def get(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return {k: v for k, v in r.items() if k != "guest"}
        raise KeyError(reservation_id)
