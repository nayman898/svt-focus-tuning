# 2004 Ford Focus SVT Turbo — Stage-2 V2 Intake Manifold (`30°/32°` OEM TB + `iacv_flat_face` + Real-STL 3D Flood-Fill Verified)

Custom 2-piece 3D-printed composite intake manifold upper (`PPA-CF` / `PAHT-CF`) for the 2.0L Zetec-E Turbo (`Pulsar G25-550`, `18 psig` boost), matching the verified **OEM 2002–2004 Focus SVT / ST170 throttle body orientation (`30.0°` upward pitch, `32.0°` forward yaw, `43.8°` compound turn)** with Codex's `iacv_flat_face` sealing architecture, an enlarged `Ø12.4 mm` internal IACV feed duct, a cast-in underside fairing web, and a Real-STL 3D flood-fill audit.

## Key Engineering Highlights

- **Verified OEM SVT / ST170 Throttle Body Orientation & Packaging:**
  - `30.0°` upward pitch and `32.0°` forward yaw (`43.8°` compound turn), `flange_back_offset_mm = [41.0, -35.5, 36.0]`, `codex_neck_blend` (`116`-station spherical-angle loft, `0.42 × chord` Bezier handles), and `28`-station `flange_back_fillet_axial_mm = 10.0 mm` collar.
  - Gives `7.3 mm` clearance from TB flange to Cyl 4 runner, `22.3 mm` from simulated `65 mm` TB body to Cyl 4 runner, `maxZ = 91.36 mm` (below `+94.5 mm` boot beads), and `split_right_print_oriented` `Z = 254.63 mm` (fits Centauri Carbon 2 `256³ mm` bed).
  - `79 × 79 mm` square bolt pattern (`Ø7.0 mm` holes) with `[5.0, -7.0] mm` bore eccentricity, flat sealing face (`oring_groove.enabled = false`), traced kidney IACV bypass opening, and `6.25 mm` rear socket relief (`0.0 mm³` interference, `100%` washer support).
  - `cable_bracket_boss` is currently disabled (`enabled = false`) pending physical cable-bracket placement verification.
- **Raised IACV Pedestal, `Ø12.4 mm` Internal Feed Duct & Cast-In Fairing Web:**
  - Raised IACV pedestal (`top_z = 73.5 mm`, `supply_elbow_z = 60.0 mm`, `supply_pocket_bottom_z = 53.8 mm`, `base_z = 18.0 mm`, `44.0 × 64.0 mm` pad) with `468`-ray IACV floor `11.790 mm` center / `11.794 mm` min.
  - Enlarged `Ø12.4 mm` internal IACV feed (`L = 78.36 mm`, `R_min = 9.66 mm`, `1` connected component, `0.0 mm³` exterior breakthrough, `1e-6 mm³` solid obstruction) with a cast-in `-Z` underside fairing web eliminating any floating under-tube air gap.
  - Minimum clearance across all active structural checks is `5.032 mm` (`main_air_to_feed = 5.032 mm`, `iacv_mounting_face = 5.043 mm`, `iacv_bolts_and_outlet = 5.872 mm`, `socket_clearance = 6.275 mm`, `flange_holes = 9.026 mm`).
- **Real-STL 3D Flood-Fill Audit & Zero-Decimation Close-Ups:**
  - Direct 3D flood-fill (`dx = 2.0 mm`) on the capped exported `svt_intake_manifold_v2_1piece_full.stl` (`stl/geometry_validation.json` -> `real_stl_3d_flood_audit`): `0` 3D air leaks, `100%` isolated continuous IACV duct, `0` floating under-tube ambient-air voxels, and `0` overhanging IACV pedestal columns.
  - Zero-decimation ray-traced close-ups from head-on (`-tb_axis`) and rear-top (`+X/+Y/+Z`) saved to [07_tb_iacv_slicer_closeups.png](file:///C:/Users/nlm89/source/repos/svt-focus-tuning/cad/intake_manifold_v2/fitment/07_tb_iacv_slicer_closeups.png).
- **WOT 3D Plenum & Runner Balance:**
  - Flush conformal quarter-circle bellmouths (`0.0%` solid shadow blockage), `taper_cyl1_area_ratio = 0.50`, internal `rear_wall_flow_guide` (`blend_x = [48.0, 161.0] mm`, `depth = 24.0 mm`), and progressive per-cylinder entry sweep (`44 / 45 / 48 / 48 mm`, `Z = 12 / 10 / 8 / 8 mm`, axial angles `0° / 2° / 5° / 11.5°`).
  - **3D FVM (`dx = 4.0 mm`, `46,033` cells, `223` iters):** `ΔP = 2.1268 kPa` (`0.3085 psi`), cylinder maldistribution spread = `6.461%`, shares `[25.301, 25.303, 25.505, 23.890]%`, `0.0%` mass error, `0.0 cm³` STL wall overlap.
  - **1D Network (`7,000 RPM / 18 psig`):** `VE spread = 1.15%`, `ΔP_total = 2.280 kPa` (`0.331 psi`), plenum volume `1.859 L`.

## 3-Grid Convergence Index (GCI) & Provenance

Provenance `case_id`: `stage2v2_75c572a8_edf60946` (`stl/airflow_verification.json`).

| Grid `dx` | Fluid Cells | Outer Iters | `ΔP` (kPa) | 3D Spread (%) | Shares (Cyl 1 / 2 / 3 / 4 %) | Status |
|---|---|---|---|---|---|---|
| `4.0 mm` | `46,033` | `223` | `2.1268` | `6.461` | `25.301 / 25.303 / 25.505 / 23.890` | `CONVERGED` (`tol_mom = 2e-4`) |
| `3.0 mm` | `108,976` | `211` | `2.0552` | `7.115` | `25.687 / 25.124 / 25.282 / 23.908` | `CONVERGED` (`tol_mom = 2e-4`) |
| `2.5 mm` | `188,633` | `496` | `1.9776` | `7.031` | `25.448 / 25.445 / 25.416 / 23.690` | `CONVERGED` (`tol_mom = 4e-4`) |

- Richardson extrapolated `ΔP`: `1.8432 ± 0.168 kPa` (`p = 2.5`, monotonic).
- GCI 3D spread: `7.031 ± 0.981%`.
- `2.0 mm` aligned (`367,413` cells) and half-shifted boundary checks pass with symmetric `[362]` / `[360]` outlet face counts.

## Generated STLs (Centauri Carbon 2 `256 mm³` Bed Fit)

All 10 STLs in `stl/` are single-body volumes (`body_count = 1`):

- `svt_intake_manifold_v2_1piece_full.stl` (`450.61 × 200.5 × 143.0 mm`, `1414.66 cm³`, reference only)
- `svt_intake_manifold_v2_split_left_cyl1_2.stl` (`195.98 × 216.75 × 159.59 mm`, `616.78 cm³`, CC2=True)
- `svt_intake_manifold_v2_split_right_cyl3_4_tb.stl` (`254.63 × 216.75 × 159.59 mm`, `1013.95 cm³`, CC2=True)
- `svt_intake_manifold_v2_split_left_print_oriented.stl` (`159.59 × 216.75 × 195.98 mm`, `616.78 cm³`, CC2=True)
- `svt_intake_manifold_v2_split_right_print_oriented.stl` (`159.59 × 216.75 × 254.63 mm`, `1013.95 cm³`, CC2=True)
- `svt_v2_runner_boot_fit_gauge.stl` (`56.8 × 56.8 × 44.0 mm`, `29.29 cm³`, CC2=True)
- `svt_v2_tb_flange_fit_gauge.stl` (`96.0 × 100.0 × 4.0 mm`, `24.30 cm³`, CC2=True)
- `svt_v2_iacv_flange_fit_gauge.stl` (`44.0 × 64.0 × 4.0 mm`, `9.73 cm³`, CC2=True)
- `svt_v2_alignment_dowel_pins.stl` (`20.0 × 41.8 × 5.5 mm`, `2.05 cm³`, CC2=True)
- `svt_v2_flat_face_iacv_fit_coupon.stl` (`96.0 × 100.0 × 4.0 mm`, `23.31 cm³`, CC2=True)

## Manufacturing & Physical Qualification Requirements

CFD and CAD verification alone do **not** qualify a 3D-printed composite manifold for `18–25 psig` underhood boost service. Before engine installation:

1. **Print & Post-Cure:** Print the split halves in `PPA-CF` or `PAHT-CF` (`100%` wall/perimeter density, dry filament, skirt/outer brim only — no raft since right half Z is `254.63 mm`), then oven-anneal per filament manufacturer schedule.
2. **Epoxy Seal & Bond:** Bond the split joint with alignment dowels and coat internal/external pressure boundaries with high-temp automotive epoxy (e.g., `Loctite E-120HP` / `3M DP420` or equivalent) to eliminate micro-porosity.
3. **Physical Fit-Coupon Check:** Print `svt_v2_flat_face_iacv_fit_coupon.stl` and verify BBK/OEM `65 mm` TB bolt pattern, bore alignment, IACV kidney seal land, and rear `M6` socket clearance before committing full halves.
4. **Bench Pressure Test:** Cap runner spigots and TB/IACV ports and soap-bubble / pressure-decay test the assembled manifold at `20–25 psi` (`1.38–1.72 bar`) for at least `15–30 minutes` with zero leaks or joint creep.
