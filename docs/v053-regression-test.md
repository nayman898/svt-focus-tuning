# v053 staged regression test

Candidate: [Rev-Match Anticipation, Restored Street Burbles, Rolling Idle Handoff & v29.26 Remnant Cleanup](../tunes/v053-revmatch-burble-cleanup.md)
([`v053-revmatch-burble-cleanup.hpt`](../tunes/v053-revmatch-burble-cleanup.hpt)).  
Exact parent and immediate rollback: [v052](../tunes/v052-dashpot-cold-fuel-revmatch.md)
([`v052-dashpot-cold-fuel-revmatch.hpt`](../tunes/v052-dashpot-cold-fuel-revmatch.hpt)).

## Scope of Calibration
Derived from paired-20261211-121001-c67c5663-v052-drive and full 342-parameter v29.26 remnant audit: (1) Restores street burbles by reverting v040/v042's raised [ECM] 44605 2,000/3,000 RPM decel spark cells to 4.00 / -8.00 deg and lowering [ECM] 32720 Open Loop Decel Load vs. RPM from 0.13 to 0.06 so closed-throttle engine braking (0.08-0.12 Load) stays fueled until [ECM] 44496 (2.80 s) expires instead of cutting fuel in 0.6-1.2 s. (2) Keeps v052's stop-start takeoff win ([ECM] 33264=1.200) while raising [ECM] 33262 Accelerator Pump Tip-In Threshold 0.002 -> 0.060 lb/min so idle MAF ripple (+/-0.020 lb/min) never triggers it. (3) Enables [ECM] 44324 Cylair Anticipation Logic to eliminate ~200 ms Load-behind-MAF lag on fast rev-match blips. (4) Raises [ECM] 44214 Idle Minimum VSS (3 -> 10 mph) and [ECM] 44248 Idle Dashpot Minimum VSS to Enable (4 -> 12 mph) so closed-loop RPM Ctrl (STIT) engages while rolling to a stop. (5) Closes the last two v29.26 remnants: [ECM] 44588/[ECM] 44590 0.80 Load summer IAT/ECT spark protection zero holes and [ECM] 44511 3,500 RPM 1.02-1.03 lean-of-stoich cells.

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v053-revmatch-burble-cleanup.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.
