# v039 drive with ProLink AFR

The owner reports the drive felt very good and the readings looked aligned.
The supplied drive recording contains VCM AFR alone. The earlier paired
session used a different transform and cannot verify this drive's readings.
Use the new transform provisionally and verify its input before changing fuel.

The VCM channel is now 40093, MPVI2.1 → Lambda → AFR (14.7) Gasoline. Its label
does not establish the programmed conversion. In this drive, the strongest
sign of a measurement issue is the low end. From **23.42 to 99.16 s**, AFR
stayed below 8.0 with a median **7.41**. The PCM reported Stoich through this
interval, and front narrowband voltage varied through its switching range
(row-weighted P5–P95 **0.146–0.882 V**). Together these make a sustained actual
7.4 AFR implausible. Low analog voltage, wiring or ground reference, controller
state, and the transform/input path are candidates.

The high endpoint is a different case. The **22.384 AFR** ceiling often
appears during **Injector Cut**, including about **47.5 s** at the ceiling
while cut is reported. That is consistent with oxygen-rich exhaust on
overrun and carries no quantitative fueled-mixture information. Some high
readings also appear around entry to and exit from cut. Outside the floor
episode, an early warm idle window at **174–225 s** shows median **15.48 AFR**
with a switching narrowband. The end idle window at **563–569 s** shows
median **15.34 AFR**. There is no measured serial lambda for those windows.

| VCM interval | Observed condition | Median indicated AFR | Median commanded lambda × 14.7 | Min pressure PID |
| --- | --- | ---: | ---: | ---: |
| 388.19–390.58 s | Power Demand Enrich, logged load ≥1.2 | 12.27 | 12.08 | 39.05 psi |
| 399.77–402.77 s | Power Demand Enrich, logged load ≥1.2 | 11.74 | 11.32 | 40.00 psi |
| 457.51–459.31 s | Power Demand Enrich, logged load ≥1.2 | 11.76 | 11.24 | 40.00 psi |

These are row-weighted medians over selected contiguous high-load windows
with no correction for sensor delay. They are neither full-throttle
identification nor measured boost. The 0.2–0.5 AFR differences are unresolved
given the ProLink behavior. The pressure PID ranges **39.05–45.55 psi** in
the full log and is lower in the high-load examples than in the previous
paired idle recording (**44.87–45.30 psi**). Given the reported fuel-pressure
sensor and pump-voltage CELs, check exact DTCs and freeze frames and verify
pressure against the independent gauge before interpreting commanded duty or
making a fuel change.

No zero RPM was recorded. There were still short dips, including **607 RPM
at 522.889 s** and **602 RPM at 531.926 s**, both recovered. The final
idle-feedback window had median **958 RPM** and range **880–1,023 RPM**.
The prior v038 warm restart stalled after a rev. This drive began with the
engine already idling at **190 F**, so it does not repeat that startup test.

Preserved inputs are the native HPL and CSV at
`logs/2026-11-22-v039-drive-prolink/`. The export has 56,607 rows over
1.395–569.224 s, with no gap greater than 26 ms and five duplicate timestamps
with differing channel values. STFT and absolute TPS are entirely blank.
Desired RPM, VSS, raw analog voltage, module voltage and raw rail-sensor
voltage are absent. No paired SCG, DTC snapshot or original manifest
accompanies this capture.

For the next comparison, use a paired parked capture of **SCG serial lambda,
raw ProLink volts and converted AFR**. A normal serial reading when raw
ProLink voltage goes near zero points to the analog path. Normal raw voltage
with an implausible converted value points to the Scanner transform. For the
programmed 0–5 V endpoints, **14.7 AFR corresponds to about 2.44 V**. Capturing
rail-sensor voltage and module voltage alongside the pressure PID will also
help interpret the reported codes. Keep tuning decisions on hold for the
affected load range until the measurement channels are reconciled.
