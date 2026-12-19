# v039 parked warm-restart test

Use `v039-startup-idle-spark-margin.hpt` for a parked comparison against the
November 22 v038 warm-restart stall. The change tests whether additional spark
headroom during startup helps catch idle after throttle release. The immediate
rollback file is `v038-ps-disable.hpt`.

1. Record VCM and SCG before a warm restart near the previous 188 F condition.
   Keep the Greddy BOV, accessories, and clutch position consistent. Save the
   channel configuration and mark engine start so the early runtime window can
   be compared. Include RPM, target, timing/source, IAC, TPS, ECT, loop and
   fuel sources, module voltage, and valid wideband when available.
2. Observe closed-throttle idle first. If it settles, use one gentle blip to
   about 2,000–2,300 RPM and let it return without touching the pedal. Mark the
   release and restart-relative time. The v038 log caught the first blip in
   this range, so this step checks for regressions.
3. If the catch is clean, a single progressive test at a higher peak while
   still in the early startup state can provide better coverage. End the run
   on a severe undershoot, throttle rescue, stall, or abnormal operation.
   Do not chase the original multi-blip stall by repeating failed attempts.

Compare spark at comparable RPM error, minimum RPM, time below target,
IAC command, fuel state, wideband and recovery. A stable low-RPM blip establishes
coverage for that blip only. The original sequence reached 3,883 RPM shortly
after the warm restart. The startup spark hypothesis gains support if spark
response changes in the covered operating window. A repeat failure or
unchanged timing should redirect the audit to the remaining limiter, air and
fuel hypotheses. Cold crank is a separate voltage and fueling measurement.
