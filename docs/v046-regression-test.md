# v046 staged regression test

Candidate: [Boost WOT Fuel Ramp & High-RPM Enrichment Margin](../tunes/v046-boost-fuel-ramp-margin.md)
([`v046-boost-fuel-ramp-margin.hpt`](../tunes/v046-boost-fuel-ramp-margin.hpt)).  
Exact parent and immediate rollback: [v042](../tunes/v042-idle-o2-revert-rev-catch.md)
([`v042-idle-o2-revert-rev-catch.hpt`](../tunes/v042-idle-o2-revert-rev-catch.hpt)).

## Scope of Calibration
Derived from 52-minute logs/long-drive.csv (312,815 rows, 36.05 lb/min peak, Load 2.21, 0 stalls): (1) [ECM] 44504 Open Loop Delay Blending Ramp at 0.10 takes ~2.0 full seconds after gear shifts to ramp Eq from 1.00 to 0.77, causing 12.4-13.5 AFR while already at 10-14 psi boost (Load 1.4-1.75); raising 44504 to 0.60 (~0.43 s ramp) delivers boost enrichment before boost climbs. (2) Full-boost differential fuel pressure drooped from 45.1 psi (idle) to 38.80 psi (Load 2.20, 35.7 lb/min), and with v035's 0.77 lambda cells at 5,000-7,400 RPM, steady WOT ran ~11.73-12.16 true AFR (12.02-12.45 MPVI) with water/meth OFF; richening [ECM] 44511 Rows 7-8 (53.71% and 68.36% TPS) to 0.74 at 4,000-4,500 RPM and 0.73 at 5,000-7,400 RPM restores safe ~11.1-11.3 true AFR margin under boost while the owner monitors real fuel pressure.

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v046-boost-fuel-ramp-margin.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.
