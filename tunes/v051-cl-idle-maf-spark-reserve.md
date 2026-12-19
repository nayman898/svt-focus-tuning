# v051 — Closed-Loop Idle Polish: Revert OL TPS/Base, Flatten 0.60-0.65 V MAF Cliff & 9 deg Idle Spark Reserve (on v050)

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v050](v050-open-loop-idle-o2-heater-maf.md).

- **Candidate Binary**: [v051-cl-idle-maf-spark-reserve.hpt](v051-cl-idle-maf-spark-reserve.hpt)
  - Size: `255629` bytes
  - SHA-256: `D9A1203BB90C0C6CF2D7728BB0B4C91E2DA530EF8CEBA2C35132F3074B6C96B6`
- **Parent Binary**: [v050-open-loop-idle-o2-heater-maf.hpt](v050-open-loop-idle-o2-heater-maf.hpt)
  - Size: `254957` bytes
  - SHA-256: `3380BAB17D56C74621C72FEDC3A456FAC978FE313AF2F502BE1C68E107269D62`

---

## Calibration Rationale

Derived from v050-cl2.csv (4.9 min, LTIT -0.055 -> -0.064 lb/min, STIT -0.15 lb/min) while keeping Closed Loop active at idle for year-round seasonal compensation: (1) [ECM] 32731 (0/1,500 RPM 0.00 -> 200.00) and [ECM] 44511 (1,000 RPM Rows 1-3 0.95/0.95/0.97 -> 1.00) revert unused OL-idle edits so light-throttle takeoff stays cleanly Closed Loop; (2) [ECM] 12163 MAF Airflow vs. Voltage flattens the upper-idle rich cliff where Eq=0.994-1.003 at 0.50-0.56 lb/min jumped to Eq=1.051-1.080 at 0.62-0.68 lb/min (Col 9 / 0.60 V -6.0%, Col 10 / 0.65 V -6.5%, keeping Cols 6-8 at Eq 1.000); (3) [ECM] 44578 & 44579 Idle Spark In Gear & P/N lowered 12.00 -> 9.00 deg based on v050-cl2.csv's own Low-Spark (6.2 deg) window, which cut 1 Hz spark SD in half (2.54 -> 1.33 deg), lowered 1 Hz RPM bounce (24.8 -> 21.5), dropped total RPM SD (32.3 -> 29.4), and eliminated MBT hits (0 vs 136 at 12.0 deg).

---

## Detailed Parameter Changes

### `[ECM] 32731` — Open Loop Fuel TPS Thresh vs. RPM
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 0.00 | **200.00** | RPM 0; 0 RPM: restore Closed Loop takeoff baseline |
| 2 | 1 | 0.00 | **200.00** | RPM 1500; 1,500 RPM: restore Closed Loop pull-away baseline |

### `[ECM] 44511` — Fuel Base vs. RPM vs. TPS
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 0.95 | **1.00** | RPM 1000; 15.6% TPS @ 1,000 RPM: restore stoich base |
| 2 | 1 | 0.95 | **1.00** | RPM 1000; 19.5% TPS @ 1,000 RPM: restore stoich base |
| 3 | 1 | 0.97 | **1.00** | RPM 1000; 23.4% TPS @ 1,000 RPM: restore stoich base |

### `[ECM] 12163` — MAF Airflow vs. Voltage
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 9 | N/A | **-6.00%** | 0.6V; 0.60 V: remove +6.1% upper-idle rich cliff (Eq 1.061 -> ~1.00) |
| 1 | 10 | N/A | **-6.50%** | 0.65V; 0.65 V: remove +7.5% fan/takeoff rich cliff (Eq 1.075 -> ~1.00) |

### `[ECM] 44578` — Spark Idle In Gear vs. ECT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 12.00 | **9.00** | -254 F: 9.00 deg idle spark torque reserve |
| 2 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |
| 3 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |
| 4 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |
| 5 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |

### `[ECM] 44579` — Spark Idle P/N vs. ECT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 12.00 | **9.00** | -254 F: 9.00 deg idle spark torque reserve |
| 2 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |
| 3 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |
| 4 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |
| 5 | 1 | 12.00 | **9.00** | 254 F: 9.00 deg idle spark torque reserve |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v050`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Open Loop Fuel TPS Thresh vs. RPM, Fuel Base vs. RPM vs. TPS, MAF Airflow vs. Voltage, Spark Idle In Gear vs. ECT, Spark Idle P/N vs. ECT.
   - Zero unintended table or scalar differences across the entire calibration.

---

## Owner VCM Editor Inspection & Validation Guide

> [!IMPORTANT]
> Always validate candidate changes against the parent calibration before flashing to the vehicle.
> The assistant NEVER initiates live ECU writes or vehicle actuation.

### Pre-Flash Inspection:
1. Open VCM Editor (the running instance is pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log` and verify only intended parameters differ.
3. Verify `Edit > Calibration Details > Notes` has the appended revision summary.
4. Once verified, flash `v051-cl-idle-maf-spark-reserve.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
