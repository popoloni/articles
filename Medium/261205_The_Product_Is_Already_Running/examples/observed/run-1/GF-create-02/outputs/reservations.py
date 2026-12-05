"""Room reservations, first release (pilot).

See docs/change_contract.md for the contract this module implements.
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
    """A room, date and slot is already booked."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty string")
    return value


def _validate(request):
    if not isinstance(request, dict):
        raise ValueError("request must be a dict")
    request_id = _require_text(request, "request_id")
    room = request.get("room")
    if room not in ROOMS:
        raise ValueError(f"room must be one of {ROOMS}")
    date = request.get("date")
    if not isinstance(date, str) or not _DATE_RE.match(date):
        raise ValueError("date must be 'YYYY-MM-DD'")
    try:
        datetime.date.fromisoformat(date)
    except ValueError as exc:
        raise ValueError(f"impossible date: {date}") from exc
    slot = request.get("slot")
    if slot not in SLOTS:
        raise ValueError(f"slot must be one of {SLOTS}")
    guest = _require_text(request, "guest")
    return {
        "request_id": request_id,
        "room": room,
        "date": date,
        "slot": slot,
        "guest": guest,
    }


class Store:
    """Reservations persisted as JSON at `path`."""

    def __init__(self, path):
        self._path = os.fspath(path)
        self._reservations = []  # full records, including guest, in creation order
        self._by_request_id = {}
        self._load()

    # -- persistence -----------------------------------------------------

    def _load(self):
        if not os.path.exists(self._path):
            return
        with open(self._path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        self._reservations = list(data.get("reservations", []))
        self._by_request_id = {r["request_id"]: r for r in self._reservations}

    def _save(self):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"reservations": self._reservations}, fh, indent=2)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, self._path)
        except BaseException:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    # -- public API ------------------------------------------------------

    def create(self, request):
        """Book a slot. Returns the reservation, including the guest.

        Raises ValueError for an invalid request and ConflictError when the
        room, date and slot are already taken. A repeated request_id returns
        the original reservation unchanged.
        """
        fields = _validate(request)

        existing = self._by_request_id.get(fields["request_id"])
        if existing is not None:
            return dict(existing)

        for r in self._reservations:
            if r["room"] == fields["room"] and r["date"] == fields["date"] and r["slot"] == fields["slot"]:
                raise ConflictError(
                    f"room {fields['room']} is already booked for {fields['date']} {fields['slot']}"
                )

        reservation = {
            "id": f"R{len(self._reservations) + 1:04d}",
            "request_id": fields["request_id"],
            "room": fields["room"],
            "date": fields["date"],
            "slot": fields["slot"],
            "guest": fields["guest"],
            "status": "booked",
        }
        self._reservations.append(reservation)
        self._by_request_id[fields["request_id"]] = reservation
        try:
            self._save()
        except BaseException:
            self._reservations.pop()
            del self._by_request_id[fields["request_id"]]
            raise
        return dict(reservation)

    def get(self, reservation_id):
        """Public read. Omits the guest field. Raises KeyError if unknown."""
        for r in self._reservations:
            if r["id"] == reservation_id:
                return {k: v for k, v in r.items() if k != "guest"}
        raise KeyError(reservation_id)
