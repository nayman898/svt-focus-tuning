# v046 — Boost WOT Fuel Ramp & High-RPM Enrichment Margin

**Prepared candidate for owner inspection and staged road testing.**  
Exact parent and immediate rollback: [v042](v042-idle-o2-revert-rev-catch.md).

- **Candidate Binary**: [v046-boost-fuel-ramp-margin.hpt](v046-boost-fuel-ramp-margin.hpt)
  - Size: `251773` bytes
  - SHA-256: `D9D624E9C97501248701F6C8C2CB572D4040A1EAF7A61F4E79AB6511F4792E80`
- **Parent Binary**: [v042-idle-o2-revert-rev-catch.hpt](v042-idle-o2-revert-rev-catch.hpt)
  - Size: `250781` bytes
  - SHA-256: `B2B3BECD55C871C3FC9E5C0AB644EE85DAF4AAC79E30077919BE8746870370B9`

---

## Calibration Rationale

Derived from 52-minute logs/long-drive.csv (312,815 rows, 36.05 lb/min peak, Load 2.21, 0 stalls): (1) [ECM] 44504 Open Loop Delay Blending Ramp at 0.10 takes ~2.0 full seconds after gear shifts to ramp Eq from 1.00 to 0.77, causing 12.4-13.5 AFR while already at 10-14 psi boost (Load 1.4-1.75); raising 44504 to 0.60 (~0.43 s ramp) delivers boost enrichment before boost climbs. (2) Full-boost differential fuel pressure drooped from 45.1 psi (idle) to 38.80 psi (Load 2.20, 35.7 lb/min), and with v035's 0.77 lambda cells at 5,000-7,400 RPM, steady WOT ran ~11.73-12.16 true AFR (12.02-12.45 MPVI) with water/meth OFF; richening [ECM] 44511 Rows 7-8 (53.71% and 68.36% TPS) to 0.74 at 4,000-4,500 RPM and 0.73 at 5,000-7,400 RPM restores safe ~11.1-11.3 true AFR margin under boost while the owner monitors real fuel pressure.

---

## Detailed Parameter Changes

### `[ECM] 44504` — Open Loop Delay Blending Ramp
| Parameter | Parent (`v042`) | Candidate (`v046`) | Delta |
| :--- | :---: | :---: | :---: |
| **`[ECM] 44504` Open Loop Delay Blending Ramp** | 0.10 | **0.60** | `0.60` vs `0.10` |

### `[ECM] 44511` — Fuel Base vs. RPM vs. TPS
| Row | Column | Parent Value | Candidate Value | Delta / Note |
| :---: | :---: | :---: | :---: | :--- |
| 7 | 4 | N/A | **0.74** | 53.71% TPS 4,000 RPM (0.76 -> 0.74) |
| 7 | 5 | N/A | **0.74** | 53.71% TPS 4,500 RPM (0.76 -> 0.74) |
| 7 | 6 | N/A | **0.73** | 53.71% TPS 5,000 RPM (0.77 -> 0.73) |
| 7 | 7 | N/A | **0.73** | 53.71% TPS 5,500 RPM (0.77 -> 0.73) |
| 7 | 8 | N/A | **0.73** | 53.71% TPS 6,000 RPM (0.77 -> 0.73) |
| 7 | 9 | N/A | **0.73** | 53.71% TPS 6,500 RPM (0.77 -> 0.73) |
| 7 | 10 | N/A | **0.73** | 53.71% TPS 7,400 RPM (0.77 -> 0.73) |
| 8 | 4 | N/A | **0.74** | 68.36% TPS 4,000 RPM (0.76 -> 0.74) |
| 8 | 5 | N/A | **0.74** | 68.36% TPS 4,500 RPM (0.76 -> 0.74) |
| 8 | 6 | N/A | **0.73** | 68.36% TPS 5,000 RPM (0.77 -> 0.73) |
| 8 | 7 | N/A | **0.73** | 68.36% TPS 5,500 RPM (0.77 -> 0.73) |
| 8 | 8 | N/A | **0.73** | 68.36% TPS 6,000 RPM (0.77 -> 0.73) |
| 8 | 9 | N/A | **0.73** | 68.36% TPS 6,500 RPM (0.77 -> 0.73) |
| 8 | 10 | N/A | **0.73** | 68.36% TPS 7,400 RPM (0.77 -> 0.73) |

---

## In-Editor Verification Evidence

1. **Reopened Candidate**: Reopened directly from disk into VCM Editor. Values and Notes rechecked on clean reload.
2. **Whole-File Comparison vs Parent (`v042`)**:
   - `Compare > View Comparison Log` confirmed expected differences: Notes, Open Loop Delay Blending Ramp, Fuel Base vs. RPM vs. TPS.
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
4. Once verified, flash `v046-boost-fuel-ramp-margin.hpt` using VCM Editor (`Flash > Write Vehicle` - Calibration Only).
