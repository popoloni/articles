"""Room reservations, first release (pilot).

Reservations are persisted as a JSON file. Only the Python standard library is used.
"""

import datetime
import json
import os
import re
import tempfile

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ConflictError(Exception):
    """Raised when the room, date and slot are already reserved."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate(request):
    if not isinstance(request, dict):
        raise ValueError("request must be a dict")
    request_id = _require_text(request, "request_id")
    guest = _require_text(request, "guest")

    room = request.get("room")
    if room not in ROOMS:
        raise ValueError(f"room must be one of {', '.join(ROOMS)}")

    slot = request.get("slot")
    if slot not in SLOTS:
        raise ValueError(f"slot must be one of {', '.join(SLOTS)}")

    date = request.get("date")
    if not isinstance(date, str) or not _DATE_RE.match(date):
        raise ValueError("date must be a YYYY-MM-DD string")
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise ValueError(f"date is not a real calendar date: {date}") from None

    return {
        "request_id": request_id,
        "room": room,
        "date": date,
        "slot": slot,
        "guest": guest,
    }


class Store:
    """JSON-file-backed store of reservations.

    Every operation re-reads the file, so a Store sees reservations written by
    other Store instances (including those created before a restart).
    """

    def __init__(self, path):
        self._path = os.fspath(path)

    # -- persistence -----------------------------------------------------

    def _load(self):
        if not os.path.exists(self._path):
            return []
        with open(self._path, "r", encoding="utf-8") as fh:
            text = fh.read()
        if not text.strip():
            return []
        return json.loads(text)

    def _save(self, reservations):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(reservations, fh, indent=2)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, self._path)
        except BaseException:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    # -- public API ------------------------------------------------------

    def create(self, request):
        """Book a slot and return the reservation (including the guest)."""
        fields = _validate(request)
        reservations = self._load()

        for existing in reservations:
            if existing["request_id"] == fields["request_id"]:
                return dict(existing)

        for existing in reservations:
            if (existing["room"] == fields["room"]
                    and existing["date"] == fields["date"]
                    and existing["slot"] == fields["slot"]):
                raise ConflictError(
                    f"room {fields['room']} is already booked for "
                    f"{fields['date']} {fields['slot']}"
                )

        next_number = 1 + max(
            (int(r["id"][1:]) for r in reservations), default=0
        )
        reservation = {
            "id": f"R{next_number:04d}",
            "request_id": fields["request_id"],
            "room": fields["room"],
            "date": fields["date"],
            "slot": fields["slot"],
            "guest": fields["guest"],
            "status": "booked",
        }
        reservations.append(reservation)
        self._save(reservations)
        return dict(reservation)

    def get(self, reservation_id):
        """Return the reservation without its guest field. Unknown id raises KeyError."""
        for existing in self._load():
            if existing["id"] == reservation_id:
                return {k: v for k, v in existing.items() if k != "guest"}
        raise KeyError(reservation_id)
