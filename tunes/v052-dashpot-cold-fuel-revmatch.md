# v052 — Cure 1.5k Rolling Rev Hang, Trim Rich Cold Starts & Improve Rev-Match / Burble Window (on v051)

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v051](v051-cl-idle-maf-spark-reserve.md).

- **Candidate Binary**: [v052-dashpot-cold-fuel-revmatch.hpt](v052-dashpot-cold-fuel-revmatch.hpt)
  - Size: `256749` bytes
  - SHA-256: `F0EF2798D264DE835FCDD29FA72499A9FC463A8A82548E53A213A590EAC293B0`
- **Parent Binary**: [v051-cl-idle-maf-spark-reserve.hpt](v051-cl-idle-maf-spark-reserve.hpt)
  - Size: `255629` bytes
  - SHA-256: `D9A1203BB90C0C6CF2D7728BB0B4C91E2DA530EF8CEBA2C35132F3074B6C96B6`

---

## Calibration Rationale

Derived from paired-20261208-145107-aca8b067-v051/vcm.csv, test-ground.csv (45 F), and cold-start-ng-v048.csv (70-90 F): (1) Rolling rev hang (~1,500 RPM until < 3 mph, t=182-195 s) is caused by [ECM] 32986 Idle Dashpot Min (0.35 lb/min at 1,150 RPM -> 0.29 lb/min floor at 950 RPM) and [ECM] 32945 Dashpot Max Clip (0.10-0.60 lb/min across 0-20 mph); lowering both drops rolling coastdown to ~1,050-1,150 RPM while preserving a stall cushion. (2) Rich 11s cold-start warmup (Eq 0.66-0.85 lambda in test-ground.csv & cold-start-ng-v048.csv) comes from stock [ECM] 44516 Cold Enrich Decay subtracting 0.16-0.23 lambda across 25-120 F @ 6-60 s; trimming ~40% lifts cold warmup to ~12.6-13.3 AFR while keeping 0-2 s catch rich. (3) Sluggish downshift rev-matching is caused by DFCO cutting fuel at 22.2 AFR during blips (t=213.7 s & 805.3 s) and 17-20.7 AFR tip-in lean bogs (t=135.7/147.8/909.8 s) with [ECM] 33264=0.000; enabling conservative Accelerator Pump Tip-In ([ECM] 33263 1.000->0.500 s, [ECM] 33264 0.000->1.200) and raising DFCO thresholds ([ECM] 44491 14->30 mph, 44492 10->22 mph, 44496 1.40->2.80 s) keeps downshift blips fueled and widens the v033 -8/-10 deg burble window.

---

## Detailed Parameter Changes

### `[ECM] 32986` — Idle Dashpot Minimum vs. Desired Idle RPM
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 3 | 1 | 0.35 | **0.14** | RPM 1150; 1,150 RPM: drop 950-RPM idle dashpot floor 0.29 -> 0.12 lb/min |

### `[ECM] 32945` — Idle Dashpot Max Clip vs. VSS
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | 0.10 | **0.04** | 0 mph: minimal residual clip with stall cushion |
| 2 | 1 | 0.10 | **0.05** | 10 mph: stop low-speed 1,330-1,500 RPM coast hang |
| 3 | 1 | 0.10 | **0.08** | 15 mph: smooth rolling drop to ~1,050-1,150 RPM |
| 4 | 1 | 0.60 | **0.25** | 20 mph: remove 6x jump that held 48-50% IAC at 1,500 RPM |

### `[ECM] 44516` — Fuel Base Cold Enrich Decay vs. ECT vs. ERT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 5 | 4 | 0.23 | **0.14** | 6 s @ 25 F |
| 5 | 5 | 0.23 | **0.14** | 6 s @ 40 F |
| 5 | 6 | 0.18 | **0.11** | 6 s @ 60 F |
| 5 | 7 | 0.18 | **0.10** | 6 s @ 90 F |
| 5 | 8 | 0.16 | **0.09** | 6 s @ 120 F |
| 6 | 4 | 0.23 | **0.13** | 10 s @ 25 F |
| 6 | 5 | 0.23 | **0.13** | 10 s @ 40 F |
| 6 | 6 | 0.18 | **0.10** | 10 s @ 60 F |
| 6 | 7 | 0.15 | **0.09** | 10 s @ 90 F |
| 6 | 8 | 0.12 | **0.07** | 10 s @ 120 F |
| 7 | 4 | 0.21 | **0.11** | 30 s @ 25 F |
| 7 | 5 | 0.20 | **0.10** | 30 s @ 40 F |
| 7 | 6 | 0.11 | **0.07** | 30 s @ 60 F |
| 7 | 7 | 0.10 | **0.06** | 30 s @ 90 F |
| 7 | 8 | 0.09 | **0.05** | 30 s @ 120 F |
| 8 | 4 | 0.11 | **0.06** | 60 s @ 25 F |
| 8 | 5 | 0.08 | **0.05** | 60 s @ 40 F |
| 8 | 6 | 0.08 | **0.04** | 60 s @ 60 F |
| 8 | 7 | 0.08 | **0.04** | 60 s @ 90 F |
| 8 | 8 | 0.03 | **0.02** | 60 s @ 120 F |

### `[ECM] 33263` — Accelerator Pump Tip In Filter
| Parameter | Parent (`v051`) | Candidate (`v052`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 33263` Accelerator Pump Tip In Filter** | 1.000 s | **0.500 s** | `0.500` vs `1.000` |

### `[ECM] 33264` — Accelerator Pump Tip In Multiplier
| Parameter | Parent (`v051`) | Candidate (`v052`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 33264` Accelerator Pump Tip In Multiplier** | 0.000 | **1.200** | `1.200` vs `0.000` |

### `[ECM] 44491` — Minimum VSS to Allow DFCO
| Parameter | Parent (`v051`) | Candidate (`v052`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44491` Minimum VSS to Allow DFCO** | 14.00 mph | **30.00 mph** | `30.00` vs `14.00` |

### `[ECM] 44492` — Maximum VSS to Disable DFCO
| Parameter | Parent (`v051`) | Candidate (`v052`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44492` Maximum VSS to Disable DFCO** | 10.00 mph | **22.00 mph** | `22.00` vs `10.00` |

### `[ECM] 44496` — DFCO Closed Throttle Delay
| Parameter | Parent (`v051`) | Candidate (`v052`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44496` DFCO Closed Throttle Delay** | 1.40 s | **2.80 s** | `2.80` vs `1.40` |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v051`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Idle Dashpot Minimum vs. Desired Idle RPM, Idle Dashpot Max Clip vs. VSS, Fuel Base Cold Enrich Decay vs. ECT vs. ERT, Accelerator Pump Tip In Filter, Accelerator Pump Tip In Multiplier, Minimum VSS to Allow DFCO, Maximum VSS to Disable DFCO, DFCO Closed Throttle Delay.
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
4. Once verified, flash `v052-dashpot-cold-fuel-revmatch.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
