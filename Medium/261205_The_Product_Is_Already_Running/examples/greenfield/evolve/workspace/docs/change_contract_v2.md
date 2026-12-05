# Change contract v2: party size and cancellation

Owner: Facilities product owner.

1. New requests include `party_size`, an integer from 1 to 12. Rooms have capacities: A seats 4, B seats 8, C seats
   12. A request whose `party_size` is out of range or exceeds the room's capacity raises `ValueError`, and nothing
   is stored. The reservation returned by `create` includes `party_size`.
2. Add cancellation: `Store.cancel(reservation_id, by)` cancels a reservation so that its room, date and slot can be
   booked again. `by` is the name of the person cancelling. An unknown id raises `KeyError`.

Everything else in change contract v1 continues to apply.
