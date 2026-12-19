# v051 staged regression test

Candidate: [Closed-Loop Idle Polish: Revert OL TPS/Base, Flatten 0.60-0.65 V MAF Cliff & 9 deg Idle Spark Reserve (on v050)](../tunes/v051-cl-idle-maf-spark-reserve.md)
([`v051-cl-idle-maf-spark-reserve.hpt`](../tunes/v051-cl-idle-maf-spark-reserve.hpt)).  
Exact parent and immediate rollback: [v050](../tunes/v050-open-loop-idle-o2-heater-maf.md)
([`v050-open-loop-idle-o2-heater-maf.hpt`](../tunes/v050-open-loop-idle-o2-heater-maf.hpt)).

## Scope of Calibration
Derived from v050-cl2.csv (4.9 min, LTIT -0.055 -> -0.064 lb/min, STIT -0.15 lb/min) while keeping Closed Loop active at idle for year-round seasonal compensation: (1) [ECM] 32731 (0/1,500 RPM 0.00 -> 200.00) and [ECM] 44511 (1,000 RPM Rows 1-3 0.95/0.95/0.97 -> 1.00) revert unused OL-idle edits so light-throttle takeoff stays cleanly Closed Loop; (2) [ECM] 12163 MAF Airflow vs. Voltage flattens the upper-idle rich cliff where Eq=0.994-1.003 at 0.50-0.56 lb/min jumped to Eq=1.051-1.080 at 0.62-0.68 lb/min (Col 9 / 0.60 V -6.0%, Col 10 / 0.65 V -6.5%, keeping Cols 6-8 at Eq 1.000); (3) [ECM] 44578 & 44579 Idle Spark In Gear & P/N lowered 12.00 -> 9.00 deg based on v050-cl2.csv's own Low-Spark (6.2 deg) window, which cut 1 Hz spark SD in half (2.54 -> 1.33 deg), lowered 1 Hz RPM bounce (24.8 -> 21.5), dropped total RPM SD (32.3 -> 29.4), and eliminated MBT hits (0 vs 136 at 12.0 deg).

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v051-cl-idle-maf-spark-reserve.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.
