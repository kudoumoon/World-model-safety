# Calibration-selected joint operating point

The joint policy point was selected using calibration layout 0 only. The selection minimized the sum of absolute progress and coverage differences from `pure_age/q0.5` across the calibration seeds over the predeclared risk and age grid. The selected point was `risk=0.50`, `age=0.25`, with mean calibration distance `0.2118`.

The fixed test evaluator verifies that its configured joint point equals this calibration selection before evaluating any test layout or noise condition. Test collision outcomes do not participate in point selection.
