# v044 warm-restart idle spark ceiling trial

The 16:46 v042 log recorded timing near 6 degrees around target RPM after a warm restart. Four deep dips followed despite spark and idle air increasing during recovery. This trial tests whether a little more spark headroom near target improves the initial recovery. The active startup limit was not recorded. [Idle review](../reports/2026-11-25-v042-idle-sweeps.md)

| ECM 44568 coolant temperature | Time since start | v042 ceiling term | v044 ceiling term |
| --- | ---: | ---: | ---: |
| 150 F | 30 s | -39 degrees | -36 degrees |
| 150 F | 97.5 s | -39 degrees | -36 degrees |

ECM 44568 contributes the coolant and runtime term of the startup spark ceiling. Around 190-196 F and between 30 and 97.5 seconds, linear interpolation raises that term by about 2.3-2.4 degrees. The additional ceiling tapers toward the adjacent coolant and runtime rows. The PCM determines actual timing. [HP Tuners Ford spark parameter descriptions](https://www.hptuners.eu/help/vcm_editor_parameters_ford_eng_spark_advance.htm)

Reopened from disk in VCM Editor. The whole-file comparison against v042 lists ECM 44568 only among calibrated parameters. All axes and body values were checked and embedded Notes preserve the parent prefix.

- Candidate [`v044-warm-restart-idle-spark.hpt`](v044-warm-restart-idle-spark.hpt) is 251,597 bytes. SHA-256 `76BB164E069CD34649D2EAC7D9EB369E7F468F8EFB5914A6A314AF5B74822165`.
- Parent and rollback [`v042-idle-o2-revert-rev-catch.hpt`](v042-idle-o2-revert-rev-catch.hpt) is 250,781 bytes. SHA-256 `B2B3BECD55C871C3FC9E5C0AB644EE85DAF4AAC79E30077919BE8746870370B9`.

Status is file verified. Owner priority is persistent settled-idle hunting. This candidate affects an early-runtime spark ceiling and has no direct table delta at or beyond the 165-second runtime row. Its effect on settled idle remains unproven. Hold the candidate test while reviewing the persistent hunting and the reported fuel-system faults and clutch-related dips. [Parked test card](../docs/v044-regression-test.md)
