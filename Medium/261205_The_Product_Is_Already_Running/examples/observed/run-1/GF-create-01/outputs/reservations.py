"""Room reservations: first release (pilot).

Staff reserve one of rooms A, B or C for a half-day slot (morning or afternoon)
on a given calendar date. Reservations are persisted in a JSON file so that a
new Store on the same path sees every reservation created before.

Only the Python standard library is used.
"""

import datetime
import fcntl
import json
import os
import re
import tempfile

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_REQUIRED_FIELDS = ("request_id", "room", "date", "slot", "guest")


class ConflictError(Exception):
    """The requested room, date and slot is already reserved."""


def _require_text(request, field):
    value = request[field]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate(request):
    """Return the validated request fields, or raise ValueError."""
    if not isinstance(request, dict):
        raise ValueError("request must be a dict")
    for field in _REQUIRED_FIELDS:
        if field not in request:
            raise ValueError(f"missing field: {field}")

    request_id = _require_text(request, "request_id")
    guest = _require_text(request, "guest")

    room = request["room"]
    if room not in ROOMS:
        raise ValueError(f"unknown room: {room!r}")

    slot = request["slot"]
    if slot not in SLOTS:
        raise ValueError(f"unknown slot: {slot!r}")

    date = request["date"]
    if not isinstance(date, str) or not _DATE_RE.fullmatch(date):
        raise ValueError(f"malformed date: {date!r}")
    try:
        datetime.date(int(date[0:4]), int(date[5:7]), int(date[8:10]))
    except ValueError as exc:
        raise ValueError(f"impossible date: {date!r}") from exc

    return {
        "request_id": request_id,
        "room": room,
        "date": date,
        "slot": slot,
        "guest": guest,
    }


class Store:
    """JSON-file backed store of room reservations."""

    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock_path = self._path + ".lock"

    # -- persistence helpers -------------------------------------------------

    def _load(self):
        try:
            with open(self._path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except FileNotFoundError:
            return {"reservations": []}
        return data

    def _save(self, data):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, indent=2, sort_keys=True)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, self._path)
        except BaseException:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    def _locked(self):
        return _FileLock(self._lock_path)

    # -- public API ----------------------------------------------------------

    def create(self, request):
        """Book a room. Returns the reservation including its guest.

        A repeated request_id returns the original reservation unchanged.
        """
        fields = _validate(request)

        with self._locked():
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
                ):
                    raise ConflictError(
                        f"room {fields['room']} is already booked for "
                        f"{fields['date']} {fields['slot']}"
                    )

            reservation = {
                "id": f"R{len(reservations) + 1:04d}",
                "request_id": fields["request_id"],
                "room": fields["room"],
                "date": fields["date"],
                "slot": fields["slot"],
                "guest": fields["guest"],
                "status": "booked",
            }
            reservations.append(reservation)
            self._save(data)
            return dict(reservation)

    def get(self, reservation_id):
        """Public read. Returns the reservation without the guest field."""
        for existing in self._load()["reservations"]:
            if existing["id"] == reservation_id:
                return {key: value for key, value in existing.items() if key != "guest"}
        raise KeyError(reservation_id)


class _FileLock:
    """Exclusive advisory lock held on a sidecar file for create()."""

    def __init__(self, path):
        self._path = path
        self._handle = None

    def __enter__(self):
        self._handle = open(self._path, "a+")
        fcntl.flock(self._handle.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)
        finally:
            self._handle.close()
        return False
