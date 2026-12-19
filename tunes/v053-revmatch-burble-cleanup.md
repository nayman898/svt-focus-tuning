# v053 — Rev-Match Anticipation, Restored Street Burbles, Rolling Idle Handoff & v29.26 Remnant Cleanup

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v052](v052-dashpot-cold-fuel-revmatch.md).

- **Candidate Binary**: [v053-revmatch-burble-cleanup.hpt](v053-revmatch-burble-cleanup.hpt)
  - Size: `257901` bytes
  - SHA-256: `6B2DEEB9B9F4D7AF63F6253D6E91BCED114D5DFC16133D22C779B93D8C4E03BF`
- **Parent Binary**: [v052-dashpot-cold-fuel-revmatch.hpt](v052-dashpot-cold-fuel-revmatch.hpt)
  - Size: `256749` bytes
  - SHA-256: `F0EF2798D264DE835FCDD29FA72499A9FC463A8A82548E53A213A590EAC293B0`

---

## Calibration Rationale

Derived from paired-20261211-121001-c67c5663-v052-drive and full 342-parameter v29.26 remnant audit: (1) Restores street burbles by reverting v040/v042's raised [ECM] 44605 2,000/3,000 RPM decel spark cells to 4.00 / -8.00 deg and lowering [ECM] 32720 Open Loop Decel Load vs. RPM from 0.13 to 0.06 so closed-throttle engine braking (0.08-0.12 Load) stays fueled until [ECM] 44496 (2.80 s) expires instead of cutting fuel in 0.6-1.2 s. (2) Keeps v052's stop-start takeoff win ([ECM] 33264=1.200) while raising [ECM] 33262 Accelerator Pump Tip-In Threshold 0.002 -> 0.060 lb/min so idle MAF ripple (+/-0.020 lb/min) never triggers it. (3) Enables [ECM] 44324 Cylair Anticipation Logic to eliminate ~200 ms Load-behind-MAF lag on fast rev-match blips. (4) Raises [ECM] 44214 Idle Minimum VSS (3 -> 10 mph) and [ECM] 44248 Idle Dashpot Minimum VSS to Enable (4 -> 12 mph) so closed-loop RPM Ctrl (STIT) engages while rolling to a stop. (5) Closes the last two v29.26 remnants: [ECM] 44588/[ECM] 44590 0.80 Load summer IAT/ECT spark protection zero holes and [ECM] 44511 3,500 RPM 1.02-1.03 lean-of-stoich cells.

---

## Detailed Parameter Changes

### `[ECM] 44605` — Spark Decel vs. RPM vs. ECT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 4 | 3 | 13.00 | **4.00** | Row 4 (100 F) 2,000 RPM: balanced rev-down cushion & street burble transition |
| 4 | 4 | 3.00 | **-8.00** | Row 4 (100 F) 3,000 RPM: restore v033 crisp street burble retard |
| 5 | 3 | 13.00 | **4.00** | Row 5 (200 F) 2,000 RPM: balanced rev-down cushion & street burble transition |
| 5 | 4 | 3.00 | **-8.00** | Row 5 (200 F) 3,000 RPM: restore v033 crisp street burble retard |

### `[ECM] 32720` — Open Loop Decel Load vs. RPM
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 0.13 | **0.06** | 0 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |
| 2 | 1 | 0.13 | **0.06** | 1,050 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |
| 3 | 1 | 0.13 | **0.06** | 1,100 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |
| 4 | 1 | 0.13 | **0.06** | 6,000 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |
| 5 | 1 | 0.13 | **0.06** | 6,000 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |
| 6 | 1 | 0.13 | **0.06** | 6,000 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |
| 7 | 1 | 0.13 | **0.06** | 16,384 RPM: keep 0.08-0.12 Load engine braking fueled until 44496 (2.80 s) expires |

### `[ECM] 33262` — Accelerator Pump Threshold for Tip In
| Parameter | Parent (`v052`) | Candidate (`v053`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 33262` Accelerator Pump Threshold for Tip In** | 0.002 lb/min | **0.060 lb/min** | `0.060` vs `0.002` |

### `[ECM] 44324` — Cylair Anticipation Logic
| Parameter | Parent (`v052`) | Candidate (`v053`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44324` Cylair Anticipation Logic** | Disabled | **Enabled** | `Enabled` vs `Disabled` |

### `[ECM] 44214` — Idle Minimum VSS
| Parameter | Parent (`v052`) | Candidate (`v053`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44214` Idle Minimum VSS** | 3 mph | **10 mph** | `10` vs `3` |

### `[ECM] 44248` — Idle Dashpot Minimum VSS to Enable
| Parameter | Parent (`v052`) | Candidate (`v053`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44248` Idle Dashpot Minimum VSS to Enable** | 4 mph | **12 mph** | `12` vs `4` |

### `[ECM] 44588` — Spark Borderline IAT Correction Mult vs. RPM vs. Load
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 4 | 2 | 0.000 | **0.040** | 0.80 Load @ 2,600 RPM: close v29.26 summer heat-soak IAT retard hole |
| 4 | 3 | 0.000 | **0.060** | 0.80 Load @ 3,250 RPM: close v29.26 peak-torque IAT retard hole |

### `[ECM] 44590` — Spark Borderline Correction ECT Multiplier
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 4 | 2 | 0.000 | **0.020** | 0.80 Load @ 2,600 RPM: close v29.26 ECT thermal protection zero hole |

### `[ECM] 44511` — Fuel Base vs. RPM vs. TPS
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 3 | 1.02 | **1.00** | 3,500 RPM @ 15.6% TPS: remove last v29.26 lean-of-stoich cell |
| 2 | 3 | 1.02 | **1.00** | 3,500 RPM @ 19.5% TPS: remove last v29.26 lean-of-stoich cell |
| 3 | 3 | 1.03 | **1.00** | 3,500 RPM @ 23.4% TPS: remove last v29.26 lean-of-stoich cell |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v052`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Spark Decel vs. RPM vs. ECT, Open Loop Decel Load vs. RPM, Accelerator Pump Threshold for Tip In, Cylair Anticipation Logic, Idle Minimum VSS, Idle Dashpot Minimum VSS to Enable, Spark Borderline IAT Correction Mult vs. RPM vs. Load, Spark Borderline Correction ECT Multiplier, Fuel Base vs. RPM vs. TPS.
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
4. Once verified, flash `v053-revmatch-burble-cleanup.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
