# v044 warm-restart idle test

Deferred following the owner?s priority clarification. First review persistent settled-idle hunting. This early-runtime candidate has no demonstrated remedy for the ongoing hot-idle fluctuation.

Use this card once the revision note records the file verification. This is a parked comparison with v042 and targets the idle dips after a warm restart. The comparison capture is the 16:46 session, where the engine dropped to 303 RPM about 69 seconds after restart.

1. Before starting, save the current DTCs and freeze frames. If a fuel-pressure or pump supply fault is active, verify pressure and pump supply before evaluating the tune. Keep the transmission in neutral and set the parking brake.
2. For the first warm restart after the owner installs v044, start paired logging before cranking. Aim for an initial coolant temperature near 188 F if the car is already warm. Keep HVAC off, the steering stationary and the clutch position fixed after start. Mark crank, clutch release and any observed radiator fan onset.
3. Let the engine idle without throttle input for up to 130 seconds if it remains stable. End the run on a stall or a pronounced dip. Save both recordings through the event.
4. Compare 30-98 seconds after first sustained running RPM, with similar coolant temperature and clutch/accessory conditions. Check spark near 944 RPM, minimum RPM, dips below 800 RPM, time below 850 RPM and rebound peaks. A shorter or milder dip with comparable conditions supports the trial. A stall or repeated severe dips ends the trial.

The private Stationary Idle Diagnosis Scanner profile is based on the saved 16:50 config and adds requests for engine runtime, idle control mode and A/C clutch state. The active profile and channel population need checking on capture. Desired idle, pressure and module voltage are priorities. If the PCM exposes a clutch pedal switch, verify its state while parked with ignition on and the engine off before considering any running clutch comparison.

The exact calibration parent and rollback file is `v042-idle-o2-revert-rev-catch.hpt`. This is the recorded comparison baseline with the unresolved idle stall. Parked validation is required before any driving evaluation.
