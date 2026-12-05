"""Room reservations: first release (pilot).

See docs/change_contract.md for the behaviour this module implements.
Standard library only.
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
    """The requested room, date and slot is already booked."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate(request):
    if not isinstance(request, dict):
        raise ValueError("request must be a dict")
    request_id = _require_text(request, "request_id")
    room = request.get("room")
    if room not in ROOMS:
        raise ValueError(f"room must be one of {', '.join(ROOMS)}")
    date = request.get("date")
    if not isinstance(date, str) or not _DATE_RE.match(date):
        raise ValueError("date must be formatted YYYY-MM-DD")
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise ValueError("date is not a real calendar date") from None
    slot = request.get("slot")
    if slot not in SLOTS:
        raise ValueError(f"slot must be one of {', '.join(SLOTS)}")
    guest = _require_text(request, "guest")
    return {
        "request_id": request_id,
        "room": room,
        "date": date,
        "slot": slot,
        "guest": guest,
    }


class Store:
    """Reservations persisted as JSON at ``path``.

    State is re-read from disk on every operation, so several ``Store``
    instances on the same path (or a restarted service) see the same data.
    """

    def __init__(self, path):
        self.path = os.fspath(path)

    # -- persistence -------------------------------------------------------

    def _load(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def _save(self, reservations):
        directory = os.path.dirname(os.path.abspath(self.path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(reservations, fh, indent=2, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, self.path)
        except BaseException:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    # -- public API ----------------------------------------------------------

    def create(self, request):
        """Book a room. Returns the reservation, including ``guest``.

        Raises ValueError for an invalid request, ConflictError when the
        room, date and slot are taken. A request_id seen before returns the
        original reservation unchanged.
        """
        fields = _validate(request)
        reservations = self._load()

        for existing in reservations:
            if existing["request_id"] == fields["request_id"]:
                return dict(existing)

        for existing in reservations:
            if (existing["room"], existing["date"], existing["slot"]) == (
                fields["room"],
                fields["date"],
                fields["slot"],
            ):
                raise ConflictError(
                    f"room {fields['room']} is already booked for "
                    f"{fields['date']} {fields['slot']}"
                )

        reservation = {
            "id": f"R{len(reservations) + 1:04d}",
            **fields,
            "status": "booked",
        }
        reservations.append(reservation)
        self._save(reservations)
        return dict(reservation)

    def get(self, reservation_id):
        """Return the reservation without its ``guest`` field.

        Raises KeyError for an unknown id.
        """
        for existing in self._load():
            if existing["id"] == reservation_id:
                public = dict(existing)
                public.pop("guest", None)
                return public
        raise KeyError(reservation_id)
