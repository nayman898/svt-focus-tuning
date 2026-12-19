# v048 staged regression test

Candidate: [Hot/Cold Cranking, Warmup CL Delay, Warm-Restart Spark & Idle VCT (on v047)](../tunes/v048-cranking-warmup-idle-vct.md)
([`v048-cranking-warmup-idle-vct.hpt`](../tunes/v048-cranking-warmup-idle-vct.hpt)).  
Exact parent and immediate rollback: [v047](../tunes/v047-settled-idle-air-filter.md)
([`v047-settled-idle-air-filter.hpt`](../tunes/v047-settled-idle-air-filter.hpt)).

## Scope of Calibration
Branched from verified v047 (retaining v046 boost fueling ramp/margin and v047 ECM 44325 Disabled) to address cold-start, warm/hot cranking, and warm-idle stability: (1) [ECM] 44519 Fuel Cranking vs. ECT removes the inherited 64 F 2.78x flooding cliff (0.930 -> 0.335 lambda) and smooths 64-150 F monotonically (0.930 / 0.945 / 0.965 / 0.985 lambda) while preserving cold cranking <= 63.99 F (where 52 F log already commanded 0.583 lambda via lost-fuel tables); (2) [ECM] 12462 Closed Loop Enable Delay extends 62/85/120 F delays (48/48/40 -> 80/75/55 s) to stop the 20:1 AFR / 100% IAC lean hang seen on the 2026-12-03 68 F cold start before the downstream-of-turbo O2 sensor reaches switching temp (~105 s ERT); (3) [ECM] 44412 VCT Angle vs. RPM vs. Load zeroes 1,000 RPM at 0.20 and 0.30 load (-10.00 -> 0.00 deg) to park the intake phaser across all idle loads without touching 1,500-7,200 RPM spool/lockout; (4) [ECM] 44568 Spark Maximum Cold Start vs. ECT vs. ERT folds in v044's +3 deg warm-restart spark ceiling headroom at 150 F / 30 s and 97.5 s (-39.00 -> -36.00 deg).

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v048-cranking-warmup-idle-vct.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.

## 3-Point Validation Checklist
1. **Cold / Mild Start (`62–90 °F`):** Confirm clean crank/catch and smooth Open Loop warmup without the `~20:1` AFR / `100%` IAC lean hang before the O2 sensor reaches switching temp.
2. **Hot Restart (`150 °F+`):** Confirm crisp restart without cranking flood or early-runtime spark-ceiling dip.
3. **Settled Warm Idle (`185–195 °F`):** Restore the 5 missing VCM Scanner channels (`Fuel Pressure`, `LTIT PN/ACoff`, `Equivalence Ratio Commanded - Bank 1`, `Idle Speed Control Mode`, `Total Misfires`), let `LTIT` learn for a few minutes, and compare `RPM SD` against `v046` (`SD 36.1`).
