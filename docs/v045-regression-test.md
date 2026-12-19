# v045 settled-idle comparison

The goal is to reduce the repeated warm-idle dips and audible hunting. The candidate tests the extra idle cylinder-air filter on the v042 calibration. [Calibration audit](../reports/2026-11-25-settled-idle-calibration-audit.md)

1. Use the verified v045 file for the owner-performed parked test. Capture and retain any active codes before an install or test. If a fuel-pressure or pump-voltage fault recurs, investigate it before continuing comparisons.
2. Start both loggers with the Settled Idle Diagnosis profile. Run outdoors in neutral with parking brake set, HVAC off, closed throttle, and fixed clutch position after starting. Label the session v045.
3. Once fully warm and at least five minutes after start, record two minutes if stable. A pronounced dip or stall ends the run. Keep the whole recording.
4. Compare against the 16:30 v042 owner's log at 500-600 s and comparable ECT. That reference spans 832-1,036 RPM and spends about 6 s below 900 RPM per 100 s. Compare the RPM spread, time below 900 RPM, repeated dips and the owner's observation of smoothness. Watch pressure and mixture for new changes.

The exact rollback is `v042-idle-o2-revert-rev-catch.hpt`. The filter trial is evaluated on a parked engine with a closed throttle.
