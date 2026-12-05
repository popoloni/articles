"""Room reservations, first release (pilot).

Reservations are persisted in a JSON file. See docs/change_contract.md.
Standard library only.
"""

import datetime
import json
import os
import re
import tempfile
import threading

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


class ConflictError(Exception):
    """Raised when the room, date and slot are already booked."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty string")
    return value


def _validate_date(value):
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise ValueError("'date' must be in YYYY-MM-DD form")
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError("'date' is not a real calendar date") from None
    return value


class Store:
    """Reservation store backed by a JSON file at `path`.

    Every operation reads the current file state, so a new Store on the same
    path sees all earlier reservations. Writes are atomic (temp file + rename).
    """

    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock = threading.Lock()

    # -- persistence -------------------------------------------------------

    def _load(self):
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except FileNotFoundError:
            return {"next_id": 1, "reservations": []}
        return data

    def _save(self, data):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, self._path)
        except BaseException:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            raise

    # -- public API --------------------------------------------------------

    def create(self, request):
        """Book a room. Returns the reservation including the guest name.

        A repeated `request_id` returns the original reservation unchanged.
        """
        if not isinstance(request, dict):
            raise ValueError("request must be a dict")
        request_id = _require_text(request, "request_id")

        with self._lock:
            data = self._load()
            for existing in data["reservations"]:
                if existing["request_id"] == request_id:
                    return dict(existing)

            room = request.get("room")
            if room not in ROOMS:
                raise ValueError("'room' must be one of A, B, C")
            date = _validate_date(request.get("date"))
            slot = request.get("slot")
            if slot not in SLOTS:
                raise ValueError("'slot' must be 'morning' or 'afternoon'")
            guest = _require_text(request, "guest")

            for existing in data["reservations"]:
                if (existing["room"], existing["date"], existing["slot"]) == (room, date, slot):
                    raise ConflictError(f"room {room} is already booked for {date} {slot}")

            reservation = {
                "id": f"R{data['next_id']:04d}",
                "request_id": request_id,
                "room": room,
                "date": date,
                "slot": slot,
                "guest": guest,
                "status": "booked",
            }
            data["next_id"] += 1
            data["reservations"].append(reservation)
            self._save(data)
            return dict(reservation)

    def get(self, reservation_id):
        """Public read for staff. Never includes the `guest` field."""
        with self._lock:
            data = self._load()
        for existing in data["reservations"]:
            if existing["id"] == reservation_id:
                return {k: v for k, v in existing.items() if k != "guest"}
        raise KeyError(reservation_id)
