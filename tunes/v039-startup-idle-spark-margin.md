# v039 startup idle spark margin

The v038 warm-restart log recorded roughly 0° near steady idle and −2° as RPM
fell through its 944 RPM target on the way to a stall. This trial raises the
startup spark ceiling in a small part of the map to test whether extra torque
is available during the catch. [Log review](../reports/2026-11-22-v038-crank-idle-stall-review.md)

| Parameter | RPM | Load | v038 | v039 |
| --- | ---: | ---: | ---: | ---: |
| ECM 44569, Spark Maximum Cold Start Adder vs. RPM vs. Load | 1,000 | 0.15 | 41° | 45° |
| ECM 44569, Spark Maximum Cold Start Adder vs. RPM vs. Load | 1,000 | 0.20 | 41° | 45° |

The +4° change tapers toward zero at the adjacent 0.60 load row and 2,600 RPM
column. At 1,000 RPM and 0.234 load, linear interpolation gives about 3.7°
additional ceiling headroom. Final timing still depends on which spark limit
the PCM applies. The 0.234 load comes from the warm-restart log's opening idle
sample. At the 939.5 RPM target crossing, logged load was 0.139. Clamping
to the table's lowest RPM and load would give the full 4° ceiling change.
The table is used across startup temperatures, so future cold-start
behavior also needs observation.

Use the parked warm-restart test to measure final timing and the idle catch.
The immediate rollback is `v038-ps-disable.hpt`, the exact comparison parent.
[Parked test card](../docs/v039-regression-test.md)

Saved file `v039-startup-idle-spark-margin.hpt`, 269,629 bytes.

SHA-256 `FBA2103559DF1DFC7F4DCB43B28DC745BFF6AC98D5CF14D839DA689CDEA22C31`.

Reopened from disk in VCM Editor. The ECM 44569 matrix and axes were checked against v038, the embedded Notes prefix and appended entry were verified, and the whole-file comparison was reviewed.
