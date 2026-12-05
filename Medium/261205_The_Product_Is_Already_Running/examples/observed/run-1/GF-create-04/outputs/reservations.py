"""Room reservations, first release (pilot).

Staff reserve one of rooms A, B or C for a half-day slot (morning or
afternoon) on a calendar date. Reservations are persisted in a JSON file so a
new Store on the same path sees everything created before (service restarts).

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


class ConflictError(Exception):
    """Raised when the room, date and slot are already reserved."""


def _require_text(request, field):
    value = request.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty string")
    return value


def _validate_date(value):
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise ValueError("'date' must be a date in YYYY-MM-DD form")
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError("'date' is not a real calendar date") from None
    return value


class Store:
    """Reservation store persisted as JSON at ``path``.

    File layout::

        {"next_seq": <int>,
         "reservations": [<reservation including guest>, ...],
         "requests": {"<request_id>": "<reservation id>", ...}}
    """

    def __init__(self, path):
        self._path = os.fspath(path)
        self._lock_path = self._path + ".lock"

    # ----- persistence helpers -------------------------------------------

    def _load(self):
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                state = json.load(fh)
        except FileNotFoundError:
            return {"next_seq": 1, "reservations": [], "requests": {}}
        return state

    def _save(self, state):
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp = tempfile.mkstemp(dir=directory, prefix=".reservations-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(state, fh, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self._path)
        except BaseException:
            try:
                os.unlink(tmp)
            except FileNotFoundError:
                pass
            raise

    def _locked(self):
        """Context manager holding an exclusive inter-process lock."""
        store = self

        class _Lock:
            def __enter__(self):
                self._fh = open(store._lock_path, "a+")
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX)
                return self

            def __exit__(self, *exc):
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
                self._fh.close()
                return False

        return _Lock()

    # ----- public API ----------------------------------------------------

    def create(self, request):
        """Book a slot and return the reservation (including ``guest``).

        Raises ValueError for an invalid request (nothing stored),
        ConflictError if the room, date and slot are already booked
        (nothing stored). A request_id that was already used returns the
        original reservation unchanged.
        """
        if not isinstance(request, dict):
            raise ValueError("request must be a dict")

        request_id = _require_text(request, "request_id")

        with self._locked():
            state = self._load()

            existing_id = state["requests"].get(request_id)
            if existing_id is not None:
                for reservation in state["reservations"]:
                    if reservation["id"] == existing_id:
                        return dict(reservation)
                raise RuntimeError("corrupt store: request points to missing reservation")

            room = request.get("room")
            if room not in ROOMS:
                raise ValueError("'room' must be one of 'A', 'B' or 'C'")
            date = _validate_date(request.get("date"))
            slot = request.get("slot")
            if slot not in SLOTS:
                raise ValueError("'slot' must be 'morning' or 'afternoon'")
            guest = _require_text(request, "guest")

            for reservation in state["reservations"]:
                if (reservation["room"], reservation["date"], reservation["slot"]) == (room, date, slot):
                    raise ConflictError(
                        f"room {room} is already booked for {date} {slot}"
                    )

            seq = state["next_seq"]
            reservation = {
                "id": f"R{seq:04d}",
                "request_id": request_id,
                "room": room,
                "date": date,
                "slot": slot,
                "guest": guest,
                "status": "booked",
            }
            state["next_seq"] = seq + 1
            state["reservations"].append(reservation)
            state["requests"][request_id] = reservation["id"]
            self._save(state)
            return dict(reservation)

    def get(self, reservation_id):
        """Return the reservation without its ``guest`` field.

        Raises KeyError for an unknown id.
        """
        state = self._load()
        for reservation in state["reservations"]:
            if reservation["id"] == reservation_id:
                public = dict(reservation)
                public.pop("guest", None)
                return public
        raise KeyError(reservation_id)
