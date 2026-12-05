"""Room reservations: first release (pilot).

Reservations are persisted in a JSON file. Every operation reloads the file,
so a new Store on the same path sees all reservations created before it.
"""

import contextlib
import datetime
import json
import os
import re
import tempfile
import threading

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX platforms
    fcntl = None

ROOMS = ("A", "B", "C")
SLOTS = ("morning", "afternoon")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_REQUIRED_FIELDS = ("request_id", "room", "date", "slot", "guest")


class ConflictError(Exception):
    """The room, date and slot are already booked."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate(request):
    """Return the normalised request fields, or raise ValueError."""
    if not isinstance(request, dict):
        raise ValueError("request must be a dict")
    for field in _REQUIRED_FIELDS:
        if field not in request:
            raise ValueError(f"missing field: {field}")

    request_id = _require_text(request, "request_id")
    guest = _require_text(request, "guest")

    room = request["room"]
    if room not in ROOMS:
        raise ValueError(f"room must be one of {ROOMS}")

    slot = request["slot"]
    if slot not in SLOTS:
        raise ValueError(f"slot must be one of {SLOTS}")

    date = request["date"]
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
    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock_path = self._path + ".lock"
        self._mutex = threading.RLock()

    # -- persistence -----------------------------------------------------

    @contextlib.contextmanager
    def _exclusive(self):
        """Serialise writers within this process and across processes."""
        with self._mutex:
            if fcntl is None:
                yield
                return
            directory = os.path.dirname(os.path.abspath(self._path))
            os.makedirs(directory, exist_ok=True)
            with open(self._lock_path, "a") as lock_file:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
                try:
                    yield
                finally:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    def _load(self):
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except FileNotFoundError:
            return {"reservations": []}
        if not isinstance(data, dict) or not isinstance(data.get("reservations"), list):
            raise ValueError(f"corrupt reservation store: {self._path}")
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
            with contextlib.suppress(OSError):
                os.unlink(tmp_path)
            raise

    # -- public API ------------------------------------------------------

    def create(self, request):
        """Book a room. Returns the reservation, including the guest name.

        A request_id that was already used returns the original reservation
        unchanged and stores nothing.
        """
        fields = _validate(request)

        with self._exclusive():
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
        """Public read for staff. Omits the guest field. Unknown id -> KeyError."""
        with self._mutex:
            for existing in self._load()["reservations"]:
                if existing["id"] == reservation_id:
                    return {k: v for k, v in existing.items() if k != "guest"}
        raise KeyError(reservation_id)
