# v038 — Power steering pressure switch disabled

Owner-confirmed installed and tested on 2026-11-22; no ECU readback. Repeated
idle dips and a warm-restart rev-stall prevent acceptance as a stable baseline.
See the [current review](../reports/2026-11-22-v038-crank-idle-stall-review.md).

Exact comparison parent and file rollback: [v037](v037-spool-vct.md),
`v037-spool-vct.hpt`. Its historical production designation does not establish
a validated rollback outcome for the present symptoms.

- Binary: `v038-ps-disable.hpt`, preserved without editing or saving.
- Size: 268189 bytes.
- SHA-256: `D1608B6F28ED674EFF76717EA3832558E13CA8203BDEE4D1DDB8DB4C7F6608A5`.
- Change: ECM 45797 Power Steering Pressure Switch, Enabled → Disabled.
- Verification now: live Editor title identifies exact v038 main and v037
  comparison files. Comparison Log — Differences lists only System / General /
  Power Steering / Power Steering Pressure Switch; v038 navigator displayed
  Disabled. The prior Enabled value is supported by preserved inventory and
  lineage. No additional engine or Notes differences appeared in this comparison;
  embedded Notes content was not separately inspected.
- Current live ECM 44568 displayed table matches the preserved v017 matrix.
  Its body displays degrees; axis unit/help details were not obtained in this
  pass. Subsequent requested navigator reads of 44569, 44519 and 44579 did not
  populate the intended tables, so their values remain archive-supported.

The owner reports a genuine Greddy BOV replacing a knockoff. It vents to
atmosphere upstream of the MAF, not between the MAF and throttle body. Its
functional effect and relationship to these symptoms remain unknown.

Test evidence comes from the complete preserved VCM sources in
`logs/2026-11-22-v038-crank-idle` and `logs/2026-11-22-v038-rev-stall`.
No paired SCG/wideband recording accompanies either capture. No numerical
calibration candidate, ECU flash, adaptation reset, or DTC clearing was performed
in this review. Inherited settings remain subject to investigation.
