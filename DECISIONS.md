# Engineering decisions

- **Availability:** Convert each participant's local working day to a UTC
  half-open interval with `zoneinfo`, subtract merged busy intervals, then
  intersect the free intervals. For E events, W local dates and F free
  intervals, preprocessing is O(E log E + W) and participant intersections
  are linear in the interval counts; memory is O(E + W + F). Candidate starts
  are emitted on the 15-minute UTC grid. Per-date conversion avoids applying
  one DST offset to a multi-week window.
- **Correctness:** Busy intervals are merged with `max(current_end, next_end)`;
  this matters for nested events. Adjacent intervals remain compatible under
  the half-open `[start, end)` contract.
- **Bookings:** A process-local re-entrant lock encloses booking reads,
  availability re-check and insert. This is safe for concurrent requests in
  this single-process stdlib server. A multi-process deployment must move this
  invariant into the database (transaction plus exclusion/unique constraint).
- **Ranking:** Optional `rank_slots` scores local midday comfort (55%), overlap
  with core hours 10:00–16:00 (30%), and distance from workday edges (15%).
  Earliest-first remains the default `find_slots` behavior for compatibility.
  Rejected: meeting popularity and attendee seniority (not present in data and
  unfair proxies); travel-time-like signals (not meaningful for remote meetings).
- **Cut:** No persistence, authentication, optional attendees, or distributed
  locking; these exceed the in-memory starter's scope.
