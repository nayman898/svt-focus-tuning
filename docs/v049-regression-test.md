# v049 staged regression test

Candidate: [Hot-Restart Idle Return Cleanup (on v048)](../tunes/v049-hot-restart-idle-return.md)
([`v049-hot-restart-idle-return.hpt`](../tunes/v049-hot-restart-idle-return.hpt)).  
Exact parent and immediate rollback: [v048](../tunes/v048-cranking-warmup-idle-vct.md)
([`v048-cranking-warmup-idle-vct.hpt`](../tunes/v048-cranking-warmup-idle-vct.hpt)).

## Scope of Calibration
Derived from 2026-12-08 paired v048 warm-start log (paired-20261208-122457-3b0e611f-v048-warm-start, 194 F start): cranking caught cleanly in <1 s, but (1) [ECM] 32959 Idle RPM Adder vs. Startup ECT commanded +464 RPM (Des 1,408 RPM) for 20 s and took 42 s to crawl back to 944 RPM; reducing 162/254 F adders (550/300 -> 150/100 RPM) yields a gentle ~1,075 RPM hot catch; (2) [ECM] 44568 Spark Maximum Cold Start clamped warm-restart idle spark to 6.0 deg mean (2.5-7.9 deg) for 165 s because 360 F remained -41/-40/-38 deg; raising 150 F and 360 F at 30/97.5/165 s to -31.00 deg restores ~14 deg idle spark headroom matching settled warm idle; (3) [ECM] 44240 & 44243 Idle Airflow Mult (Drive & P/N) commanded 1.60-1.30x excess air at 200 F, pegging STIT at -0.4500 lb/min; tapering 200/210 F cols (2-165 s) to 1.25->1.02x (200 F) and 1.20->1.02x (210 F) eliminates STIT floor saturation and the 165-200 s airflow cliff while leaving all cold columns (-20..120 F) untouched. (4) [ECM] 24020 & 24021 Fan Low Speed Enable/Disable ECT raised from 195.0/190.0 F to 202.0/195.0 F to stop low-speed fan short-cycling at warm idle (190-196 F equilibrium) while preserving boost knock margin. (5) [ECM] 44325 Cylair Use Idle Filter Coeff reverted Disabled -> Enabled after 30-min v048 cruise log (123851-v048-cruise) showed settled warm idle degraded from v046 (SD 36.1, 3.3% <880 RPM) to SD 38.4-43.9 (4.5-10.0% <880 RPM) with a near-stall at t=461 s.

## Owner Pre-Flash Verification & Safety
> [!IMPORTANT]
> The vehicle owner performs all ECU writes. The assistant NEVER initiates an ECU write, readback, DTC clear, or adaptation reset.

1. Open VCM Editor on desk PC with MPVI4 connected (instance pre-loaded with candidate vs. parent comparison).
2. Inspect `Compare > View Comparison Log`. Ensure ONLY expected parameters changed.
3. Once verified, flash `v049-hot-restart-idle-return.hpt` to vehicle using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
4. Record paired datalog using 18-channel VCM Scanner + SCG-1 Logger.

## Hot-Restart, Fan & Settled Idle Validation Checklist
1. **Settled Warm Idle (`ECM 44325 = Enabled`):** Confirm settled warm-idle stability returns to `v046`/`v042` levels (`RPM SD ~35–36`) with zero near-stalls.
2. **Hot Restart (`185–200 °F`):** Confirm Desired RPM catches gently near `~1,075 RPM`, `STIT` stays off `-0.4500`, and idle spark has `~14°` headroom.
3. **Low-Speed Fan (`202 / 195 °F`):** Confirm fan stays off during `190–196 °F` warm idle and cycles cleanly at `202 °F` ON / `195 °F` OFF.
4. **Let `LTIT` Learn:** Let the engine idle at `185 °F+` for 2–3 minutes after flashing so `LTIT` settles, then verify decel-to-stop returns smoothly to `944 RPM`.
