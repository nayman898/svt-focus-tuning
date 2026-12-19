# v050 — Smooth Open-Loop Idle (~14.2 AFR), Post-Turbo O2 Heater & Idle MAF Trim (on v049)

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v049](v049-hot-restart-idle-return.md).

- **Candidate Binary**: [v050-open-loop-idle-o2-heater-maf.hpt](v050-open-loop-idle-o2-heater-maf.hpt)
  - Size: `254957` bytes
  - SHA-256: `3380BAB17D56C74621C72FEDC3A456FAC978FE313AF2F502BE1C68E107269D62`
- **Parent Binary**: [v049-hot-restart-idle-return.hpt](v049-hot-restart-idle-return.hpt)
  - Size: `254445` bytes
  - SHA-256: `913A8F555F2EF0F4541A806829E9AFEB0C41D5272B71E73A2369EA64A3CF1E27`

---

## Calibration Rationale

Derived from 7.7-min v049.csv idle log (RPM SD 32.4, <880 RPM 1.0%, 0 near-stalls) on owner-confirmed catless turbo setup: (1) [ECM] 32916 O2S1 Heater Duty Cycle raised at 72-255 s (50/35% -> 80%) so the downstream-of-turbo narrowband O2 wakes up faster than 120 s and switches crisply during cruise/decel; (2) [ECM] 12163 MAF Airflow vs. Voltage raised +3.0% at 0.50 V (Col 6) and +5.5% across 0.53-0.65 V (Cols 7-10) to correct the ~6-7% lean idle Open Loop pocket (15.95 AFR at Eq 0.98 in v049.csv) and reduce clutch-takeoff lean dips; (3) [ECM] 32731 Open Loop Fuel TPS Thresh vs. RPM set to 0.00 at 0 and 1,500 RPM (keeping 2,000-2,500 RPM at 350.00 for full Closed Loop cruise) paired with [ECM] 44511 Fuel Base at 1,000 RPM Rows 1-3 (15.6/19.5/23.4% TPS: 1.00 -> 0.95/0.95/0.97 lambda) to hold a flat ~14.1-14.3 AFR at idle with zero narrowband rich/lean PID oscillation.

---

## Detailed Parameter Changes

### `[ECM] 32916` — O2S1 Heater Duty Cycle
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 4 | 1 | 50.00 | **80.00** | 72 s: keep post-turbo O2 hot |
| 5 | 1 | 35.00 | **80.00** | 73 s: prevent idle/cruise O2 cooling |
| 6 | 1 | 35.00 | **80.00** | 255 s: continuous post-turbo heater support |
| 7 | 1 | 35.00 | **80.00** | 255 s: continuous post-turbo heater support |

### `[ECM] 12163` — MAF Airflow vs. Voltage
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 6 | N/A | **+3.00%** | 0.5V; 0.50 V smooth transition (+3.0%) |
| 1 | 7 | N/A | **+5.50%** | 0.53V; 0.53 V idle MAF trim (+5.5%) |
| 1 | 8 | N/A | **+5.50%** | 0.54V; 0.54 V idle MAF trim (+5.5%) |
| 1 | 9 | N/A | **+5.50%** | 0.6V; 0.60 V idle MAF trim (+5.5%) |
| 1 | 10 | N/A | **+5.50%** | 0.65V; 0.65 V off-idle MAF trim (+5.5%) |

### `[ECM] 32731` — Open Loop Fuel TPS Thresh vs. RPM
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 200.00 | **0.00** | RPM 0; 0 RPM: enable steady Open Loop at idle |
| 2 | 1 | 200.00 | **0.00** | RPM 1500; 1,500 RPM: smooth Open Loop idle/takeoff; 2k-2.5k stays 350.00 CL cruise |

### `[ECM] 44511` — Fuel Base vs. RPM vs. TPS
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 1.00 | **0.95** | RPM 1000; 15.6% TPS @ 1,000 RPM: ~14.1-14.3 AFR steady idle |
| 2 | 1 | 1.00 | **0.95** | RPM 1000; 19.5% TPS @ 1,000 RPM: ~14.1-14.3 AFR steady idle |
| 3 | 1 | 1.00 | **0.97** | RPM 1000; 23.4% TPS @ 1,000 RPM: smooth tip-in transition |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v049`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, O2S1 Heater Duty Cycle, MAF Airflow vs. Voltage, Open Loop Fuel TPS Thresh vs. RPM, Fuel Base vs. RPM vs. TPS.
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
4. Once verified, flash `v050-open-loop-idle-o2-heater-maf.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
