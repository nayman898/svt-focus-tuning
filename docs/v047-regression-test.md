# v047 staged regression test

Candidate: [Settled Idle Cylinder-Air Filter Trial (on v046 Boost Base)](../tunes/v047-settled-idle-air-filter.md)
([`v047-settled-idle-air-filter.hpt`](../tunes/v047-settled-idle-air-filter.hpt)).  
Exact parent and immediate rollback: [v046](../tunes/v046-boost-fuel-ramp-margin.md)
([`v046-boost-fuel-ramp-margin.hpt`](../tunes/v046-boost-fuel-ramp-margin.hpt)).

## Scope of Calibration
Branched from validated v046 (0.44 s WOT fueling ramp; 10.51 median true SCG AFR at 19.23 psi / 38.96 lb/min). On 2026-12-03 paired drive logs, post-WOT warm idle (188-192 F, Load 0.211, IAC 35.5%) still hunts at RPM SD 36.1 (818-1,050 RPM), matching v042 post-WOT idle (SD 35.4-37.1). Isolates the single-variable extra idle cylinder-air filter trial from reports/2026-11-25-settled-idle-calibration-audit.md: disables [ECM] 44325 Cylair Use Idle Filter Coeff while keeping primary cylinder-air filter [ECM] 44323 Enabled and retaining all v046 boost fueling gains.

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v047-settled-idle-air-filter.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.

## Settled Warm-Idle A/B Test Protocol
1. **Restore missing VCM Scanner channels** before logging (`Fuel Pressure`, `LTIT PN/ACoff`, `Equivalence Ratio Commanded - Bank 1`, `Idle Speed Control Mode`, `Total Misfires`).
2. **Allow `LTIT` to learn** after flashing `v047`: warm up to `180–195 °F` and let it idle/drive normally for a few minutes so `LTIT` settles (avoiding false decel hang from a fresh KAM reset).
3. **Record 2 minutes of steady warm idle** (`185–195 °F`, neutral, clutch released/fixed, A/C off) and compare `RPM SD`, dips `< 880 RPM`, and perceived smoothness against `v046` (`SD 36.1`) and `v042` (`SD 35.4–37.1`).
