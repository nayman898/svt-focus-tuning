# v050 staged regression test

Candidate: [Smooth Open-Loop Idle (~14.2 AFR), Post-Turbo O2 Heater & Idle MAF Trim (on v049)](../tunes/v050-open-loop-idle-o2-heater-maf.md)
([`v050-open-loop-idle-o2-heater-maf.hpt`](../tunes/v050-open-loop-idle-o2-heater-maf.hpt)).  
Exact parent and immediate rollback: [v049](../tunes/v049-hot-restart-idle-return.md)
([`v049-hot-restart-idle-return.hpt`](../tunes/v049-hot-restart-idle-return.hpt)).

## Scope of Calibration
Derived from 7.7-min v049.csv idle log (RPM SD 32.4, <880 RPM 1.0%, 0 near-stalls) on owner-confirmed catless turbo setup: (1) [ECM] 32916 O2S1 Heater Duty Cycle raised at 72-255 s (50/35% -> 80%) so the downstream-of-turbo narrowband O2 wakes up faster than 120 s and switches crisply during cruise/decel; (2) [ECM] 12163 MAF Airflow vs. Voltage raised +3.0% at 0.50 V (Col 6) and +5.5% across 0.53-0.65 V (Cols 7-10) to correct the ~6-7% lean idle Open Loop pocket (15.95 AFR at Eq 0.98 in v049.csv) and reduce clutch-takeoff lean dips; (3) [ECM] 32731 Open Loop Fuel TPS Thresh vs. RPM set to 0.00 at 0 and 1,500 RPM (keeping 2,000-2,500 RPM at 350.00 for full Closed Loop cruise) paired with [ECM] 44511 Fuel Base at 1,000 RPM Rows 1-3 (15.6/19.5/23.4% TPS: 1.00 -> 0.95/0.95/0.97 lambda) to hold a flat ~14.1-14.3 AFR at idle with zero narrowband rich/lean PID oscillation.

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v050-open-loop-idle-o2-heater-maf.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.

## Validation Checklist
1. **Steady Open-Loop Warm Idle (`<= 1,500 RPM`):** Confirm AFR holds flat around **`14.0–14.4 AFR`** with zero narrowband rich/lean PID oscillation and smoother `RPM SD`.
2. **Closed-Loop Cruise (`2,000–3,500 RPM`):** Confirm Closed Loop engages cleanly at cruise (`STFT` active) with faster O2 switching from the `80%` heater duty cycle.
3. **Instant Rollback:** If you prefer Closed Loop at idle, [v049-hot-restart-idle-return.hpt](../tunes/v049-hot-restart-idle-return.hpt) is the exact previous revision.
