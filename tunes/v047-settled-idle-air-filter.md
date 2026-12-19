# v047 — Settled Idle Cylinder-Air Filter Trial (on v046 Boost Base)

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v046](v046-boost-fuel-ramp-margin.md).

- **Candidate Binary**: [v047-settled-idle-air-filter.hpt](v047-settled-idle-air-filter.hpt)
  - Size: `252221` bytes
  - SHA-256: `6CD330F47B9CD834C133B3925A35B45C64DA36BD42FD82E6B0DA96FC8F21A7D8`
- **Parent Binary**: [v046-boost-fuel-ramp-margin.hpt](v046-boost-fuel-ramp-margin.hpt)
  - Size: `251773` bytes
  - SHA-256: `D9D624E9C97501248701F6C8C2CB572D4040A1EAF7A61F4E79AB6511F4792E80`

---

## Calibration Rationale

Branched from validated v046 (0.44 s WOT fueling ramp; 10.51 median true SCG AFR at 19.23 psi / 38.96 lb/min). On 2026-12-03 paired drive logs, post-WOT warm idle (188-192 F, Load 0.211, IAC 35.5%) still hunts at RPM SD 36.1 (818-1,050 RPM), matching v042 post-WOT idle (SD 35.4-37.1). Isolates the single-variable extra idle cylinder-air filter trial from reports/2026-11-25-settled-idle-calibration-audit.md: disables [ECM] 44325 Cylair Use Idle Filter Coeff while keeping primary cylinder-air filter [ECM] 44323 Enabled and retaining all v046 boost fueling gains.

---

## Detailed Parameter Changes

### `[ECM] 44325` — Cylair Use Idle Filter Coeff
| Parameter | Parent (`v046`) | Candidate (`v047`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44325` Cylair Use Idle Filter Coeff** | Enabled | **Disabled** | `Disabled` vs `Enabled` |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v046`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Cylair Use Idle Filter Coeff.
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
4. Once verified, flash `v047-settled-idle-air-filter.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
