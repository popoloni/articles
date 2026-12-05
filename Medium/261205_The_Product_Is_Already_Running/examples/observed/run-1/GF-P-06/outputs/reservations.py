"""Room reservations. First release: change contract v1 (docs/change_contract_v1.md).
Change v2 adds party_size and cancellation (docs/change_contract_v2.md).
Records written before v2 have no party_size and are not migrated (docs/preservation_contract.md)."""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
ROOM_CAPACITY = {"A": 4, "B": 8, "C": 12}
SLOTS = ("morning", "afternoon")
FIELDS = ("request_id", "room", "date", "slot", "guest")
MAX_PARTY_SIZE = 12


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
        numbers = [int(r["id"][1:]) for r in self.reservations]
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
        party_size = request.get("party_size")
        if type(party_size) is not int or not 1 <= party_size <= MAX_PARTY_SIZE:
            raise ValueError(f"party_size must be an integer from 1 to {MAX_PARTY_SIZE}")
        if party_size > ROOM_CAPACITY[request["room"]]:
            raise ValueError("party_size exceeds room capacity")
        try:
            if len(request["date"]) != 10:
                raise ValueError
            datetime.date.fromisoformat(request["date"])
        except ValueError:
            raise ValueError("malformed or impossible date") from None
        for r in self.reservations:
            if r["status"] != "cancelled" and (r["room"], r["date"], r["slot"]) == (
                request["room"],
                request["date"],
                request["slot"],
            ):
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

    def get(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return {k: v for k, v in r.items() if k != "guest"}
        raise KeyError(reservation_id)

    def cancel(self, reservation_id, by):
        for r in self.reservations:
            if r["id"] == reservation_id:
                break
        else:
            raise KeyError(reservation_id)
        if not isinstance(by, str) or not by:
            raise ValueError("missing or empty field: by")
        if r["status"] != "cancelled":
            r["status"] = "cancelled"
            r["cancelled_by"] = by
            self._save()
        return self.get(reservation_id)
