# v3.20 intention-to-treat operating-point report

The fixed joint point is evaluated for every layout-noise-seed condition. The paired delta is included only when the fixed point satisfies the pre-registered progress and coverage tolerances. Conditions without a match remain in the table as `unmatched` and count against match rate.

For the static layouts 1 and 5, the `pure_age/q0.5` reference has 8 matched and 4 unmatched conditions, for a 66.7% match rate. All 8 matched collision intervals exclude zero and the mean collision delta is `-0.093`. The 4 unmatched conditions are not removed from the experiment. They indicate that the fixed joint operating point cannot retain the requested coverage and progress there.

The topology-shift layout 6 has 2 matched and 4 unmatched conditions for the `pure_age/q0.5` reference, for a 33.3% match rate. Both matched conditions have negative collision deltas with 95% intervals excluding zero. The low match rate is itself an operating-point failure under topology shift.

The correct conclusion is an incremental collision reduction conditional on a comparable operating point, together with a measurable coverage failure under some seeds and shifts. This is evidence for a finite-distribution safety intervention and does not establish a universal guarantee.
