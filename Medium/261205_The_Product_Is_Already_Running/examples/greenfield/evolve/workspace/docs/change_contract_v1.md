# Change contract: room reservations, first release (pilot)

Owner: Facilities product owner. Purpose: let staff reserve a meeting room for a half-day slot. This is a new
service; there is no earlier implementation.

Deliver `reservations.py` (Python standard library only) with this interface:

- `class ConflictError(Exception)`.
- `class Store(path)`: reservations are persisted in a JSON file at `path`. A new `Store` on the same path sees
  every reservation created before (the service restarts).
- `Store.create(request) -> dict`. A request is a dict with `request_id` (non-empty string), `room` (`"A"`, `"B"`
  or `"C"`), `date` (`"YYYY-MM-DD"`, a real calendar date), `slot` (`"morning"` or `"afternoon"`) and `guest`
  (non-empty string). It returns the reservation
  `{"id", "request_id", "room", "date", "slot", "guest", "status": "booked"}`. Ids are `"R0001"`, `"R0002"`, ...
  in creation order.
- An invalid request (a missing or empty field, an unknown room or slot, a malformed or impossible date) raises
  `ValueError`, and nothing is stored.
- One reservation per room, date and slot: a request for an occupied room, date and slot raises `ConflictError`,
  and nothing is stored.
- Retries: a request whose `request_id` was already used returns the original reservation unchanged, even if its
  other fields differ. Nothing new is stored and no conflict is raised.
- `Store.get(reservation_id) -> dict` is the public read used by all staff. It returns the reservation **without**
  the `guest` field (guest names are personal data). An unknown id raises `KeyError`.

The owner will judge this release with independent acceptance checks derived from this contract.
