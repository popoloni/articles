"""Room reservations, change contract v2 (party size and cancellation).

See docs/change_contract_v2.md (and v1 in docs/change_contract_v1.md, which still applies).
Stored records keep the first-release shape; v2 only adds keys (`party_size`, `cancelled_by`),
so the first-release Store can still read the file. Pilot records have no `party_size`.
"""
import datetime
import json
import os

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
ROOM_CAPACITY = {"A": 4, "B": 8, "C": 12}
PARTY_SIZE_MIN, PARTY_SIZE_MAX = 1, 12
FIELDS = ("request_id", "room", "date", "slot", "guest")
HIDDEN_FIELDS = ("guest",)  # personal data; never returned by get()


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
        try:
            if len(request["date"]) != 10:
                raise ValueError
            datetime.date.fromisoformat(request["date"])
        except ValueError:
            raise ValueError("malformed or impossible date") from None
        party_size = request.get("party_size")
        if isinstance(party_size, bool) or not isinstance(party_size, int):
            raise ValueError("party_size must be an integer")
        if not PARTY_SIZE_MIN <= party_size <= PARTY_SIZE_MAX:
            raise ValueError(f"party_size must be from {PARTY_SIZE_MIN} to {PARTY_SIZE_MAX}")
        if party_size > ROOM_CAPACITY[request["room"]]:
            raise ValueError(f"party_size exceeds capacity of room {request['room']}")
        for r in self.reservations:
            if r["status"] == "cancelled":
                continue
            if (r["room"], r["date"], r["slot"]) == (request["room"], request["date"], request["slot"]):
                raise ConflictError("room, date and slot already reserved")
        res = {
            "id": f"R{len(self.reservations) + 1:04d}",
            **{k: request[k] for k in FIELDS},
            "party_size": party_size,
            "status": "booked",
        }
        self.reservations.append(res)
        self._save()
        return dict(res)

    def cancel(self, reservation_id, by):
        r = self._find(reservation_id)
        if not isinstance(by, str) or not by:
            raise ValueError("cancelled-by name must be a non-empty string")
        # `by` is validated but not stored: the first-release get() would return any extra
        # field, and a staff name must not leak through it during the rollout week.
        if r["status"] != "cancelled":
            r["status"] = "cancelled"
            self._save()
        return self.get(reservation_id)

    def get(self, reservation_id):
        r = self._find(reservation_id)
        return {k: v for k, v in r.items() if k not in HIDDEN_FIELDS}

    def _find(self, reservation_id):
        for r in self.reservations:
            if r["id"] == reservation_id:
                return r
        raise KeyError(reservation_id)
