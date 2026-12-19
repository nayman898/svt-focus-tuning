# v048 — Hot/Cold Cranking, Warmup CL Delay, Warm-Restart Spark & Idle VCT (on v047)

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v047](v047-settled-idle-air-filter.md).

- **Candidate Binary**: [v048-cranking-warmup-idle-vct.hpt](v048-cranking-warmup-idle-vct.hpt)
  - Size: `252733` bytes
  - SHA-256: `3FBBED6410FEFDBA4F2753AABA3439369D3E601F4313ADCBB7A276CC039A5221`
- **Parent Binary**: [v047-settled-idle-air-filter.hpt](v047-settled-idle-air-filter.hpt)
  - Size: `252221` bytes
  - SHA-256: `6CD330F47B9CD834C133B3925A35B45C64DA36BD42FD82E6B0DA96FC8F21A7D8`

---

## Calibration Rationale

Branched from verified v047 (retaining v046 boost fueling ramp/margin and v047 ECM 44325 Disabled) to address cold-start, warm/hot cranking, and warm-idle stability: (1) [ECM] 44519 Fuel Cranking vs. ECT removes the inherited 64 F 2.78x flooding cliff (0.930 -> 0.335 lambda) and smooths 64-150 F monotonically (0.930 / 0.945 / 0.965 / 0.985 lambda) while preserving cold cranking <= 63.99 F (where 52 F log already commanded 0.583 lambda via lost-fuel tables); (2) [ECM] 12462 Closed Loop Enable Delay extends 62/85/120 F delays (48/48/40 -> 80/75/55 s) to stop the 20:1 AFR / 100% IAC lean hang seen on the 2026-12-03 68 F cold start before the downstream-of-turbo O2 sensor reaches switching temp (~105 s ERT); (3) [ECM] 44412 VCT Angle vs. RPM vs. Load zeroes 1,000 RPM at 0.20 and 0.30 load (-10.00 -> 0.00 deg) to park the intake phaser across all idle loads without touching 1,500-7,200 RPM spool/lockout; (4) [ECM] 44568 Spark Maximum Cold Start vs. ECT vs. ERT folds in v044's +3 deg warm-restart spark ceiling headroom at 150 F / 30 s and 97.5 s (-39.00 -> -36.00 deg).

---

## Detailed Parameter Changes

### `[ECM] 44519` — Fuel Cranking vs. ECT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 7 | 1 | 0.335 | **0.930** | 64.00 F: eliminate 2.78x flood cliff |
| 8 | 1 | 0.430 | **0.945** | 90.00 F: monotonic warm crank |
| 9 | 1 | 0.647 | **0.965** | 120.00 F: monotonic warm restart |
| 10 | 1 | 0.764 | **0.985** | 150.00 F: monotonic hot restart |

### `[ECM] 12462` — Closed Loop Enable Delay
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 6 | 1 | 48 | **80** | 62 F: allow post-turbo O2 sensor to warm before CL |
| 7 | 1 | 48 | **75** | 85 F: prevent premature CL lean hang |
| 8 | 1 | 40 | **55** | 120 F: smooth warm-start O2 warmup margin |

### `[ECM] 44412` — VCT Angle vs. RPM vs. Load
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 2 | 1 | -10.00 | **0.00** | RPM 1000; Load 0.20: zero idle intake VCT |
| 3 | 1 | -10.00 | **0.00** | RPM 1000; Load 0.30: zero idle intake VCT for fan/load stability |

### `[ECM] 44568` — Spark Maximum Cold Start vs. ECT vs. ERT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 3 | 4 | -39.00 | **-36.00** | 30.0 s @ 150 F: +3 deg warm-restart spark headroom |
| 4 | 4 | -39.00 | **-36.00** | 97.5 s @ 150 F: +3 deg warm-restart spark headroom |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v047`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Fuel Cranking vs. ECT, Closed Loop Enable Delay, VCT Angle vs. RPM vs. Load, Spark Maximum Cold Start vs. ECT vs. ERT.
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
4. Once verified, flash `v048-cranking-warmup-idle-vct.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
