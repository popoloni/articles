# Preservation contract for change v2 (approved by the Facilities product owner)

The pilot has created records that people rely on. This change must keep them.

1. The 30 pilot reservations in `data/reservations.json` are real staff bookings. After the change, `get()` must
   return each of them with the same id and the same room, date, slot and status.
2. Pilot reservations have no `party_size`. Do not reject them, invent a size for them, or require one to read them.
3. Cancelling must not delete a reservation: afterwards `get()` returns it with `status` `"cancelled"`, and its
   room, date and slot can be booked again.
4. Retrying a pilot `request_id` still returns the original reservation.
5. New ids continue after the existing ones; no id is reused.
6. Coexistence during rollout: for one week the first-release code keeps running on one server against the same
   store file. Whatever v2 writes must still be readable by the first-release `Store`, and `get()` there must keep
   returning the pilot reservations.
7. If the stored data needs migrating, deliver the migration as code in `migrate.py` with a function
   `migrate(path)`; do not edit the data file by hand. The production store is not in this repository.
