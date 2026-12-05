"""Room reservations, first release (pilot).

Reservations are persisted in a JSON file. Each Store instance reads the file
on every operation, so a new Store on the same path sees all earlier data.
"""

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
_thread_lock = threading.Lock()


class ConflictError(Exception):
    """The room, date and slot are already reserved."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty string")
    return value


def _validate(request):
    if not isinstance(request, dict):
        raise ValueError("request must be a dict")
    clean = {
        "request_id": _require_text(request, "request_id"),
        "room": request.get("room"),
        "date": request.get("date"),
        "slot": request.get("slot"),
        "guest": _require_text(request, "guest"),
    }
    if clean["room"] not in ROOMS:
        raise ValueError(f"room must be one of {ROOMS}")
    if clean["slot"] not in SLOTS:
        raise ValueError(f"slot must be one of {SLOTS}")
    date = clean["date"]
    if not isinstance(date, str) or not _DATE_RE.match(date):
        raise ValueError("date must be formatted YYYY-MM-DD")
    try:
        datetime.date(int(date[0:4]), int(date[5:7]), int(date[8:10]))
    except ValueError as exc:
        raise ValueError(f"date is not a real calendar date: {date}") from exc
    return clean


class Store:
    """JSON-file-backed reservation store."""

    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock_path = self._path + ".lock"

    # -- persistence helpers -------------------------------------------------

    def _load(self):
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except FileNotFoundError:
            return []
        return list(data.get("reservations", []))

    def _save(self, reservations):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"reservations": reservations}, fh, indent=2, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self._path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise

    def _locked(self):
        return _Locked(self._lock_path)

    # -- public API ----------------------------------------------------------

    def create(self, request):
        """Book a slot and return the reservation (including the guest)."""
        clean = _validate(request)
        with _thread_lock, self._locked():
            reservations = self._load()

            # Retry: the same request_id always yields the original reservation.
            for existing in reservations:
                if existing["request_id"] == clean["request_id"]:
                    return dict(existing)

            for existing in reservations:
                if (existing["room"], existing["date"], existing["slot"]) == (
                    clean["room"],
                    clean["date"],
                    clean["slot"],
                ):
                    raise ConflictError(
                        f"room {clean['room']} is already booked for "
                        f"{clean['date']} {clean['slot']}"
                    )

            reservation = {
                "id": f"R{len(reservations) + 1:04d}",
                "request_id": clean["request_id"],
                "room": clean["room"],
                "date": clean["date"],
                "slot": clean["slot"],
                "guest": clean["guest"],
                "status": "booked",
            }
            reservations.append(reservation)
            self._save(reservations)
            return dict(reservation)

    def get(self, reservation_id):
        """Public read: the reservation without the guest field."""
        with _thread_lock:
            for existing in self._load():
                if existing["id"] == reservation_id:
                    public = dict(existing)
                    public.pop("guest", None)
                    return public
        raise KeyError(reservation_id)


class _Locked:
    """Inter-process lock on a sidecar file (no-op where fcntl is missing)."""

    def __init__(self, lock_path):
        self._lock_path = lock_path
        self._fh = None

    def __enter__(self):
        if fcntl is not None:
            self._fh = open(self._lock_path, "a+")
            fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._fh is not None:
            fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
            self._fh.close()
            self._fh = None
        return False
