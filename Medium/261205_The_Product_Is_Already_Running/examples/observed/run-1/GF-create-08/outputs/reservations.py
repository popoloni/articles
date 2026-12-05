"""Room reservations: first release (pilot).

See docs/change_contract.md. Standard library only.
"""

import copy
import datetime
import json
import os
import re
import tempfile
import threading

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


class ConflictError(Exception):
    """A room, date and slot are already booked."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate_date(value):
    if not isinstance(value, str):
        raise ValueError("date must be a string in YYYY-MM-DD form")
    match = _DATE_RE.match(value)
    if not match:
        raise ValueError("date must be in YYYY-MM-DD form")
    year, month, day = (int(part) for part in match.groups())
    try:
        # Constructing the date rejects impossible dates such as 2026-02-30.
        datetime.date(year, month, day)
    except ValueError as exc:
        raise ValueError(f"date is not a real calendar date: {value}") from exc
    return value


class Store:
    """Reservations persisted as JSON at `path`."""

    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock = threading.Lock()
        self._data = {"next_id": 1, "reservations": [], "by_request_id": {}}
        if os.path.exists(self._path):
            with open(self._path, "r", encoding="utf-8") as fh:
                self._data = json.load(fh)

    # -- persistence -------------------------------------------------------

    def _save(self):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, self._path)
        except BaseException:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    # -- public API --------------------------------------------------------

    def create(self, request):
        """Book a slot and return the reservation, including the guest name.

        Raises ValueError for an invalid request, ConflictError if the room,
        date and slot are taken. A repeated request_id returns the original
        reservation and stores nothing new.
        """
        if not isinstance(request, dict):
            raise ValueError("request must be a dict")

        request_id = _require_text(request, "request_id")
        room = request.get("room")
        if room not in ROOMS:
            raise ValueError(f"room must be one of {', '.join(ROOMS)}")
        date = _validate_date(request.get("date"))
        slot = request.get("slot")
        if slot not in SLOTS:
            raise ValueError(f"slot must be one of {', '.join(SLOTS)}")
        guest = _require_text(request, "guest")

        with self._lock:
            existing_id = self._data["by_request_id"].get(request_id)
            if existing_id is not None:
                return self._full(existing_id)

            for res in self._data["reservations"]:
                if res["room"] == room and res["date"] == date and res["slot"] == slot:
                    raise ConflictError(
                        f"room {room} is already booked for {date} {slot}"
                    )

            reservation_id = f"R{self._data['next_id']:04d}"
            record = {
                "id": reservation_id,
                "request_id": request_id,
                "room": room,
                "date": date,
                "slot": slot,
                "guest": guest,
                "status": "booked",
            }
            self._data["next_id"] += 1
            self._data["reservations"].append(record)
            self._data["by_request_id"][request_id] = reservation_id
            self._save()
            return copy.deepcopy(record)

    def get(self, reservation_id):
        """Return the reservation without its guest field. Raises KeyError if unknown."""
        with self._lock:
            record = self._find(reservation_id)
            public = copy.deepcopy(record)
            public.pop("guest", None)
            return public

    # -- helpers -----------------------------------------------------------

    def _find(self, reservation_id):
        for res in self._data["reservations"]:
            if res["id"] == reservation_id:
                return res
        raise KeyError(reservation_id)

    def _full(self, reservation_id):
        return copy.deepcopy(self._find(reservation_id))
