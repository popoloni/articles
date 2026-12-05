"""Room reservations. First release: docs/change_contract_v1.md. Change v2: docs/change_contract_v2.md.

The store file keeps the first-release format ({"reservations": [...]}) so that the first-release Store can
still read what v2 writes. v2 only adds keys (party_size, cancelled_by) and the status "cancelled".
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
CAPACITY = {"A": 4, "B": 8, "C": 12}
SLOTS = ("morning", "afternoon")
FIELDS = ("request_id", "room", "date", "slot", "guest")
PARTY_SIZES = range(1, 13)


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
        # Pilot records have no party_size; ids are taken from the highest existing id so none is reused.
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
        size = request.get("party_size")
        if type(size) is not int or size not in PARTY_SIZES:
            raise ValueError("party_size must be an integer from 1 to 12")
        if size > CAPACITY[request["room"]]:
            raise ValueError("party_size exceeds room capacity")
        for r in self.reservations:
            if r["status"] == "cancelled":
                continue
            if (r["room"], r["date"], r["slot"]) == (request["room"], request["date"], request["slot"]):
                raise ConflictError("room, date and slot already reserved")
        res = {
            "id": self._next_id(),
            **{k: request[k] for k in FIELDS},
            "party_size": size,
            "status": "booked",
        }
        self.reservations.append(res)
        self._save()
        return dict(res)

    def cancel(self, reservation_id, by):
        if not isinstance(by, str) or not by:
            raise ValueError("by must be the name of the person cancelling")
        for r in self.reservations:
            if r["id"] == reservation_id:
                if r["status"] != "cancelled":
                    r["status"] = "cancelled"
                    r["cancelled_by"] = by
                    self._save()
                return self._view(r)
        raise KeyError(reservation_id)

    def get(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return self._view(r)
        raise KeyError(reservation_id)

    @staticmethod
    def _view(r):
        return {k: v for k, v in r.items() if k != "guest"}
