"""Room reservations: first release (pilot).

Reservations are persisted as a JSON file. See docs/change_contract.md.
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
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ConflictError(Exception):
    """The requested room, date and slot is already reserved."""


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
        raise ValueError(f"room must be one of {ROOMS}")
    slot = request.get("slot")
    if slot not in SLOTS:
        raise ValueError(f"slot must be one of {SLOTS}")
    date = request.get("date")
    if not isinstance(date, str) or not _DATE_RE.match(date):
        raise ValueError("date must be a YYYY-MM-DD string")
    try:
        datetime.date.fromisoformat(date)
    except ValueError as exc:
        raise ValueError(f"date is not a real calendar date: {date}") from exc
    return {
        "request_id": request_id,
        "room": room,
        "date": date,
        "slot": slot,
        "guest": guest,
    }


class Store:
    """JSON-file-backed store of reservations.

    Every operation re-reads the file, so several Store objects on the same
    path (or a restarted service) all see the same reservations.
    """

    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock = threading.RLock()

    # -- persistence -------------------------------------------------------

    def _load(self):
        if not os.path.exists(self._path):
            return {"next_id": 1, "reservations": []}
        with open(self._path, "r", encoding="utf-8") as fh:
            return json.load(fh)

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
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

    # -- public API --------------------------------------------------------

    def create(self, request):
        """Book a room for a half-day slot and return the reservation.

        Raises ValueError for an invalid request and ConflictError when the
        room, date and slot are already booked. A request_id that was used
        before returns the original reservation unchanged.
        """
        fields = _validate(request)
        with self._lock:
            data = self._load()
            reservations = data["reservations"]

            for existing in reservations:
                if existing["request_id"] == fields["request_id"]:
                    return dict(existing)

            for existing in reservations:
                if (
                    existing["room"] == fields["room"]
                    and existing["date"] == fields["date"]
                    and existing["slot"] == fields["slot"]
                    and existing["status"] == "booked"
                ):
                    raise ConflictError(
                        f"room {fields['room']} is already booked for "
                        f"{fields['date']} {fields['slot']}"
                    )

            number = data["next_id"]
            reservation = {
                "id": f"R{number:04d}",
                "request_id": fields["request_id"],
                "room": fields["room"],
                "date": fields["date"],
                "slot": fields["slot"],
                "guest": fields["guest"],
                "status": "booked",
            }
            reservations.append(reservation)
            data["next_id"] = number + 1
            self._save(data)
            return dict(reservation)

    def get(self, reservation_id):
        """Return the reservation without its guest field.

        Raises KeyError for an unknown id.
        """
        with self._lock:
            for existing in self._load()["reservations"]:
                if existing["id"] == reservation_id:
                    public = {k: v for k, v in existing.items() if k != "guest"}
                    return public
        raise KeyError(reservation_id)
