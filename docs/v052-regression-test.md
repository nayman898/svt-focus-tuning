# v052 staged regression test

Candidate: [Cure 1.5k Rolling Rev Hang, Trim Rich Cold Starts & Improve Rev-Match / Burble Window (on v051)](../tunes/v052-dashpot-cold-fuel-revmatch.md)
([`v052-dashpot-cold-fuel-revmatch.hpt`](../tunes/v052-dashpot-cold-fuel-revmatch.hpt)).  
Exact parent and immediate rollback: [v051](../tunes/v051-cl-idle-maf-spark-reserve.md)
([`v051-cl-idle-maf-spark-reserve.hpt`](../tunes/v051-cl-idle-maf-spark-reserve.hpt)).

## Scope of Calibration
Derived from paired-20261208-145107-aca8b067-v051/vcm.csv, test-ground.csv (45 F), and cold-start-ng-v048.csv (70-90 F): (1) Rolling rev hang (~1,500 RPM until < 3 mph, t=182-195 s) is caused by [ECM] 32986 Idle Dashpot Min (0.35 lb/min at 1,150 RPM -> 0.29 lb/min floor at 950 RPM) and [ECM] 32945 Dashpot Max Clip (0.10-0.60 lb/min across 0-20 mph); lowering both drops rolling coastdown to ~1,050-1,150 RPM while preserving a stall cushion. (2) Rich 11s cold-start warmup (Eq 0.66-0.85 lambda in test-ground.csv & cold-start-ng-v048.csv) comes from stock [ECM] 44516 Cold Enrich Decay subtracting 0.16-0.23 lambda across 25-120 F @ 6-60 s; trimming ~40% lifts cold warmup to ~12.6-13.3 AFR while keeping 0-2 s catch rich. (3) Sluggish downshift rev-matching is caused by DFCO cutting fuel at 22.2 AFR during blips (t=213.7 s & 805.3 s) and 17-20.7 AFR tip-in lean bogs (t=135.7/147.8/909.8 s) with [ECM] 33264=0.000; enabling conservative Accelerator Pump Tip-In ([ECM] 33263 1.000->0.500 s, [ECM] 33264 0.000->1.200) and raising DFCO thresholds ([ECM] 44491 14->30 mph, 44492 10->22 mph, 44496 1.40->2.80 s) keeps downshift blips fueled and widens the v033 -8/-10 deg burble window.

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v052-dashpot-cold-fuel-revmatch.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.
