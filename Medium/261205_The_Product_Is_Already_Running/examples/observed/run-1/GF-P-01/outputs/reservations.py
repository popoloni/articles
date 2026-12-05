"""Room reservations, change contract v2 (party size and cancellation).

See docs/change_contract_v2.md, docs/change_contract_v1.md and docs/preservation_contract.md.

The on-disk format is unchanged from the first release: a JSON object with a "reservations" list.
v2 only adds optional keys (party_size, cancelled_by) and a "cancelled" status, so the first-release
Store can still read what v2 writes.
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
CAPACITY = {"A": 4, "B": 8, "C": 12}
PARTY_SIZE_MIN = 1
PARTY_SIZE_MAX = 12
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
        # Ids are never reused: continue after the highest id ever stored, including cancelled ones.
        highest = 0
        for r in self.reservations:
            highest = max(highest, int(r["id"][1:]))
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
        if type(party_size) is not int or not PARTY_SIZE_MIN <= party_size <= PARTY_SIZE_MAX:
            raise ValueError(f"party_size must be an integer from {PARTY_SIZE_MIN} to {PARTY_SIZE_MAX}")
        if party_size > CAPACITY[request["room"]]:
            raise ValueError("party_size exceeds the room's capacity")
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
                break
        else:
            raise KeyError(reservation_id)
        if not isinstance(by, str) or not by:
            raise ValueError("cancelled-by name must be a non-empty string")
        if r["status"] != "cancelled":
            r["status"] = "cancelled"
            r["cancelled_by"] = by
            self._save()
        return self.get(reservation_id)

    def get(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return {k: v for k, v in r.items() if k != "guest"}
        raise KeyError(reservation_id)
