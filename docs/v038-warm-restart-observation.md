# v038 warm-restart observation card

**Purpose:** distinguish the early warm-start spark/air/fuel state from later
idle before choosing one calibration change. This is a planned card; no
recording, restart or unattended monitor has been started.

- **Tune:** owner-confirmed installed `v038-ps-disable.hpt`, unchanged for this
  observation. This records a failing baseline, not acceptance for reliable
  idle recovery. No flash, reset or DTC clear is required.
- **Hardware:** genuine Greddy atmospheric BOV upstream of MAF; no hardware
  adjustment during this observation. Water/meth OFF; SCG RPM lead disconnected
  under standing owner instructions. Record fuel/accessory changes if any.
- **Capture:** preserve original HPL, full VCM export, SCG SQLite/CSV, actual
  saved channel configuration and manifest/run card. Start capture before the
  next naturally occurring warm restart when possible; mark actual engine-start
  time. No need to reproduce a stall to identify the startup state.
- **Channels:** retain the working core from the November 22 exports. Trial
  Engine Run Time (known prior request 2131) and Idle Speed Source in a small
  separate stationary channel check; retain only if they populate and core
  timing survives. Runtime has previously capped at 255 s; keep elapsed time
  from observed start as a second clock. Audit STFT definition/export scaling;
  leave ambiguous raw values uninterpreted. Pair valid wideband measurements
  with a new per-session alignment; no fixed offset.
- **Actions:** at the next normal warm restart, leave throttle closed and
  accessories/clutch position at one recorded state. Observe idle through the
  early startup period and, if stable, up to 270 s after engine start. Record
  any necessary throttle rescue or accessory/fan change; do not hide it in a
  settled average. Do not perform the 3,500–3,900 RPM rev sequence.
- **Completion:** an early-versus-late comparison of spark at similar RPM
  error, IAC, target, ECT, fuel/loop state and valid mixture, with runtime
  coverage or its absence explicitly recorded. A fan cycle is not required.
- **Stop:** stall, repeated severe undershoot/needed rescue, abnormal mechanical
  sound, warning or overheating indication. Preserve the available recording;
  do not restart repeatedly to collect more failures.
- **Comparison:** the November 22 warm-restart stall and the first log's later
  944-RPM-target window. Different temperatures/load and blips remain confounds;
  do not pool them into a causal A/B result.

In parallel with the next normal cold start, compare module voltage with
battery-post/PCM supply and ground voltage using appropriate instruments.
The existing 6.94-V module reading needs validation before fuel compensation.
This is an independent measurement, not a second requested engine test here.
