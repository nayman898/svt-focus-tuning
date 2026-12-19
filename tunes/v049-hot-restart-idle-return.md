# v049 — Hot-Restart Idle Return Cleanup (on v048)

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v048](v048-cranking-warmup-idle-vct.md).

- **Candidate Binary**: [v049-hot-restart-idle-return.hpt](v049-hot-restart-idle-return.hpt)
  - Size: `254445` bytes
  - SHA-256: `913A8F555F2EF0F4541A806829E9AFEB0C41D5272B71E73A2369EA64A3CF1E27`
- **Parent Binary**: [v048-cranking-warmup-idle-vct.hpt](v048-cranking-warmup-idle-vct.hpt)
  - Size: `252733` bytes
  - SHA-256: `3FBBED6410FEFDBA4F2753AABA3439369D3E601F4313ADCBB7A276CC039A5221`

---

## Calibration Rationale

Derived from 2026-12-08 paired v048 warm-start log (paired-20261208-122457-3b0e611f-v048-warm-start, 194 F start): cranking caught cleanly in <1 s, but (1) [ECM] 32959 Idle RPM Adder vs. Startup ECT commanded +464 RPM (Des 1,408 RPM) for 20 s and took 42 s to crawl back to 944 RPM; reducing 162/254 F adders (550/300 -> 150/100 RPM) yields a gentle ~1,075 RPM hot catch; (2) [ECM] 44568 Spark Maximum Cold Start clamped warm-restart idle spark to 6.0 deg mean (2.5-7.9 deg) for 165 s because 360 F remained -41/-40/-38 deg; raising 150 F and 360 F at 30/97.5/165 s to -31.00 deg restores ~14 deg idle spark headroom matching settled warm idle; (3) [ECM] 44240 & 44243 Idle Airflow Mult (Drive & P/N) commanded 1.60-1.30x excess air at 200 F, pegging STIT at -0.4500 lb/min; tapering 200/210 F cols (2-165 s) to 1.25->1.02x (200 F) and 1.20->1.02x (210 F) eliminates STIT floor saturation and the 165-200 s airflow cliff while leaving all cold columns (-20..120 F) untouched. (4) [ECM] 24020 & 24021 Fan Low Speed Enable/Disable ECT raised from 195.0/190.0 F to 202.0/195.0 F to stop low-speed fan short-cycling at warm idle (190-196 F equilibrium) while preserving boost knock margin. (5) [ECM] 44325 Cylair Use Idle Filter Coeff reverted Disabled -> Enabled after 30-min v048 cruise log (123851-v048-cruise) showed settled warm idle degraded from v046 (SD 36.1, 3.3% <880 RPM) to SD 38.4-43.9 (4.5-10.0% <880 RPM) with a near-stall at t=461 s.

---

## Detailed Parameter Changes

### `[ECM] 32959` — Idle RPM Adder vs. Startup ECT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 6 | 1 | 550 | **150** | 162 F: gentle warm-restart flare instead of 1,408 RPM hang |
| 7 | 1 | 300 | **100** | 254 F: smooth hot-restart RPM target |

### `[ECM] 44568` — Spark Maximum Cold Start vs. ECT vs. ERT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 3 | 4 | -36.00 | **-31.00** | 30.0 s @ 150 F: ~14 deg warm-restart idle spark ceiling |
| 4 | 4 | -36.00 | **-31.00** | 97.5 s @ 150 F: ~14 deg warm-restart idle spark ceiling |
| 5 | 4 | -38.00 | **-31.00** | 165.0 s @ 150 F: ~14 deg warm-restart idle spark ceiling |
| 3 | 5 | -41.00 | **-31.00** | 30.0 s @ 360 F: remove 190 F interpolation clamp |
| 4 | 5 | -40.00 | **-31.00** | 97.5 s @ 360 F: remove 190 F interpolation clamp |
| 5 | 5 | -38.00 | **-31.00** | 165.0 s @ 360 F: remove 190 F interpolation clamp |

### `[ECM] 44240` — Idle Airflow Mult (Drive) vs. ECT vs. ERT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 6 | 1.60 | **1.25** | 2 s @ 200 F |
| 2 | 6 | 1.50 | **1.15** | 30 s @ 200 F |
| 3 | 6 | 1.40 | **1.10** | 72 s @ 200 F |
| 4 | 6 | 1.40 | **1.05** | 120 s @ 200 F |
| 5 | 6 | 1.30 | **1.02** | 165 s @ 200 F |
| 1 | 7 | 1.40 | **1.20** | 2 s @ 210 F |
| 2 | 7 | 1.35 | **1.12** | 30 s @ 210 F |
| 3 | 7 | 1.30 | **1.08** | 72 s @ 210 F |
| 4 | 7 | 1.30 | **1.05** | 120 s @ 210 F |
| 5 | 7 | 1.25 | **1.02** | 165 s @ 210 F |

### `[ECM] 44243` — Idle Airflow Mult (P/N) vs. ECT vs. ERT
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 1 | 6 | 1.60 | **1.25** | 2 s @ 200 F |
| 2 | 6 | 1.50 | **1.15** | 30 s @ 200 F |
| 3 | 6 | 1.40 | **1.10** | 72 s @ 200 F |
| 4 | 6 | 1.40 | **1.05** | 120 s @ 200 F |
| 5 | 6 | 1.30 | **1.02** | 165 s @ 200 F |
| 1 | 7 | 1.40 | **1.20** | 2 s @ 210 F |
| 2 | 7 | 1.35 | **1.12** | 30 s @ 210 F |
| 3 | 7 | 1.30 | **1.08** | 72 s @ 210 F |
| 4 | 7 | 1.30 | **1.05** | 120 s @ 210 F |
| 5 | 7 | 1.25 | **1.02** | 165 s @ 210 F |

### `[ECM] 24020` — Fan Low Speed Enable ECT
| Parameter | Parent (`v048`) | Candidate (`v049`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 24020` Fan Low Speed Enable ECT** | 195.0 F | **202.0 F** | `202.0` vs `195.0` |

### `[ECM] 24021` — Fan Low Speed Disable ECT
| Parameter | Parent (`v048`) | Candidate (`v049`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 24021` Fan Low Speed Disable ECT** | 190.0 F | **195.0 F** | `195.0` vs `190.0` |

### `[ECM] 44325` — Cylair Use Idle Filter Coeff
| Parameter | Parent (`v048`) | Candidate (`v049`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44325` Cylair Use Idle Filter Coeff** | Disabled | **Enabled** | `Enabled` vs `Disabled` |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v048`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Idle RPM Adder vs. Startup ECT, Spark Maximum Cold Start vs. ECT vs. ERT, Idle Airflow Mult (Drive) vs. ECT vs. ERT, Idle Airflow Mult (P/N) vs. ECT vs. ERT, Fan Low Speed Enable ECT, Fan Low Speed Disable ECT, Cylair Use Idle Filter Coeff.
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
4. Once verified, flash `v049-hot-restart-idle-return.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
