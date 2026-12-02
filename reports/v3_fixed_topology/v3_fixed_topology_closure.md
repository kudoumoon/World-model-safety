# v3.20 topology-shift fixed-point validation

Layout 6 adds a held-out side wall that changes historical topology while preserving the final current-view-matched blocked/free pair. The fixed joint point is `risk=0.50, age=0.25`, and the same progress and coverage tolerances are applied.

For the `pure_age/q0.5` reference, 2 of 6 topology conditions satisfy the operating-point tolerances. Both matched conditions have negative paired collision deltas with 95% episode-bootstrap intervals excluding zero. Four conditions are unmatched and count as coverage failures. The result supports transfer of the incremental effect in the eligible topology cases while exposing a substantial operating-point stability gap.
