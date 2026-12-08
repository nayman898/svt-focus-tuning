#!/usr/bin/env python3
"""
Parametric 3D-Printable Stage-2 V2 (Engine-Bay Packaged) Intake Manifold Generator
for 2004 Ford Focus SVT (2.0L Zetec Turbo).

Key Engine-Bay Packaging & Codex Review Updates vs V1:
  1. Dropped Plenum (-68 mm below runner boot centers): keeps plenum, center split flange,
     top NPT vacuum/boost bosses & check-valve barbs safely beneath the hanging OEM FRPS,
     Aeromotive FPR, and FocusSport strut tower bar.
  2. Swept Forward & Upward TB Neck (32 deg toward -Y front + 14 deg upward pitch): clears the
     brake fluid reservoir and coil pack while aligning cleanly toward the charge pipe.
  3. Integrated Twin-M6 Throttle/Cruise Cable Bracket Boss on upper-front TB neck shoulder.
  4. Outward-Flared 2-Bolt Ford IACV Pedestal with +Y rear 1/4-18 NPT charge-pipe supply tap
     and verified >= 4.5 mm solid floor across all 468 sampled rays.
  5. Conformal internal bellmouth quarter-circle filleting eliminating sharp < 2 mm internal
     junction lips across Cylinders 1-4 (verified via 72-ray root wall audit).

Outputs (inside cad/intake_manifold_v2/):
  stl/svt_intake_manifold_v2_1piece_full.stl
  stl/svt_intake_manifold_v2_split_left_cyl1_2.stl
  stl/svt_intake_manifold_v2_split_right_cyl3_4_tb.stl
  stl/svt_intake_manifold_v2_split_left_print_oriented.stl
  stl/svt_intake_manifold_v2_split_right_print_oriented.stl
  stl/svt_v2_runner_boot_fit_gauge.stl
  stl/svt_v2_tb_flange_fit_gauge.stl
  stl/svt_v2_iacv_flange_fit_gauge.stl
  stl/svt_v2_alignment_dowel_pins.stl
  stl/manifest.json
  fitment/01_intake_manifold_v2_overview.png
  fitment/02_interfaces_1to1_template_v2.svg
  fitment/05_exterior_transitions_closeup.png
  fitment/06_bellmouth_internal_sections.png
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Iterable

import manifold3d as md
import matplotlib

matplotlib.use("Agg")
from matplotlib.collections import LineCollection
from matplotlib.colors import LightSource
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline
from shapely.geometry import LineString, Point, Polygon as ShapelyPolygon, box
from shapely.geometry.polygon import orient
import trimesh

ROOT = Path(__file__).resolve().parent
PARAMS_PATH = ROOT / "intake_manifold_v2_parameters.json"
STL_DIR = ROOT / "stl"
FITMENT_DIR = ROOT / "fitment"


# ---------------------------------------------------------------------------
# Mesh & Manifold3D Geometry Primitives
# ---------------------------------------------------------------------------

def rounded_rect_points(width: float, height: float, radius: float, total_pts: int) -> np.ndarray:
    """
    Return (total_pts, 2) CCW points for a centered rounded rectangle.
    Uses open-interval corner sampling to guarantee zero duplicate vertices even
    when radius == width/2 == height/2 (circle).
    """
    assert total_pts % 4 == 0 and total_pts >= 16, "total_pts must be a multiple of 4 >= 16"
    per_corner = total_pts // 4
    r = min(radius, width * 0.5 - 1e-4, height * 0.5 - 1e-4)
    r = max(r, 0.2)
    pts = []
    corners = [
        (width * 0.5 - r, height * 0.5 - r),
        (-(width * 0.5 - r), height * 0.5 - r),
        (-(width * 0.5 - r), -(height * 0.5 - r)),
        (width * 0.5 - r, -(height * 0.5 - r)),
    ]
    for c_idx, (cx, cy) in enumerate(corners):
        angles = np.linspace(c_idx * 90.0 + 0.25, (c_idx + 1) * 90.0 - 0.25, per_corner)
        for a in np.radians(angles):
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
    return np.asarray(pts, dtype=np.float64)


def ellipse_points(width: float, height: float, total_pts: int = 64) -> np.ndarray:
    """Generate (N, 2) CCW points for a smooth ellipse of full extents `width` x `height`."""
    angles = np.linspace(0.0, 2.0 * math.pi, total_pts, endpoint=False)
    return np.column_stack([0.5 * width * np.cos(angles), 0.5 * height * np.sin(angles)]).astype(np.float64)


def ring_frame_points(
    center: np.ndarray,
    tangent: np.ndarray,
    up_hint: np.ndarray,
    profile_uv: np.ndarray,
) -> np.ndarray:
    """Embed a 2D (N, 2) profile onto a right-handed 3D frame orthogonal to `tangent`."""
    t_hat = tangent / np.linalg.norm(tangent)
    u_axis = np.cross(up_hint, t_hat)
    if np.linalg.norm(u_axis) < 1e-6:
        fallback = np.array([1.0, 0.0, 0.0]) if abs(t_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        u_axis = np.cross(fallback, t_hat)
    u_axis = u_axis / np.linalg.norm(u_axis)
    v_axis = np.cross(t_hat, u_axis)
    v_axis = v_axis / np.linalg.norm(v_axis)
    return center[None, :] + profile_uv[:, 0:1] * u_axis[None, :] + profile_uv[:, 1:2] * v_axis[None, :]


def loft_closed_solid(rings: list[np.ndarray]) -> trimesh.Trimesh:
    """Loft a sequence of 3D rings (shape (N, 3)) into a closed, watertight Trimesh."""
    n_rings = len(rings)
    n_pts = rings[0].shape[0]
    assert n_rings >= 2
    for r in rings:
        assert r.shape == (n_pts, 3)

    verts = list(np.vstack(rings))
    faces: list[list[int]] = []
    for k in range(n_rings - 1):
        base0 = k * n_pts
        base1 = (k + 1) * n_pts
        for i in range(n_pts):
            j = (i + 1) % n_pts
            faces.append([base0 + i, base0 + j, base1 + j])
            faces.append([base0 + i, base1 + j, base1 + i])

    c_start_idx = len(verts)
    verts.append(rings[0].mean(axis=0))
    for i in range(n_pts):
        faces.append([c_start_idx, (i + 1) % n_pts, i])

    c_end_idx = len(verts)
    verts.append(rings[-1].mean(axis=0))
    last_base = (n_rings - 1) * n_pts
    for i in range(n_pts):
        faces.append([c_end_idx, last_base + i, last_base + ((i + 1) % n_pts)])

    mesh = trimesh.Trimesh(vertices=np.asarray(verts, dtype=np.float64), faces=np.asarray(faces, dtype=np.int64), process=True)
    mesh.fix_normals()
    assert mesh.is_watertight, "Lofted mesh is not watertight"
    assert mesh.is_volume, "Lofted mesh is not a valid closed volume"
    return mesh


def trimesh_to_manifold(mesh: trimesh.Trimesh) -> md.Manifold:
    m = md.Mesh(
        vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
        tri_verts=np.asarray(mesh.faces, dtype=np.uint32),
    )
    solid = md.Manifold(m)
    assert solid.status() == md.Error.NoError, f"Manifold conversion error: {solid.status()}"
    return solid


def manifold_to_trimesh(solid: md.Manifold) -> trimesh.Trimesh:
    assert solid.status() == md.Error.NoError, f"Manifold error: {solid.status()}"
    m = solid.to_mesh()
    return trimesh.Trimesh(
        vertices=np.asarray(m.vert_properties[:, :3], dtype=np.float64),
        faces=np.asarray(m.tri_verts, dtype=np.int64),
        process=False,
    )


def m_union(solids: Iterable[md.Manifold]) -> md.Manifold:
    return md.Manifold.batch_boolean(list(solids), md.OpType.Add)


def m_diff(base: md.Manifold, cutters: Iterable[md.Manifold]) -> md.Manifold:
    cutter_list = list(cutters)
    if not cutter_list:
        return base
    combined_cutter = m_union(cutter_list) if len(cutter_list) > 1 else cutter_list[0]
    return base - combined_cutter


def make_rounded_prism(
    width: float,
    height: float,
    radius: float,
    length: float,
    segments: int = 64,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    axis: str = "x",
) -> md.Manifold:
    """Extrude a centered rounded rectangle along 'x', 'y', or 'z'."""
    uv = rounded_rect_points(width, height, radius, segments)
    solid = md.Manifold.extrude(md.CrossSection([uv.tolist()]), length).translate([0.0, 0.0, -length * 0.5])
    if axis == "x":
        solid = solid.rotate([0.0, 0.0, 90.0]).rotate([0.0, 90.0, 0.0])
    elif axis == "y":
        solid = solid.rotate([-90.0, 0.0, 0.0])
    elif axis != "z":
        raise ValueError(f"Unsupported axis {axis}")
    if center != (0.0, 0.0, 0.0):
        solid = solid.translate(list(center))
    return solid


def make_cylinder_along(p0: np.ndarray, p1: np.ndarray, radius: float, segments: int = 48) -> md.Manifold:
    """Create a cylinder spanning from 3D point p0 to p1."""
    vec = p1 - p0
    length = float(np.linalg.norm(vec))
    assert length > 1e-4
    mesh = manifold_to_trimesh(md.Manifold.cylinder(length, radius, radius, circular_segments=segments, center=True))
    mesh.apply_transform(trimesh.geometry.align_vectors(np.array([0.0, 0.0, 1.0]), vec / length))
    mesh.apply_translation((p0 + p1) * 0.5)
    return trimesh_to_manifold(mesh)


# ---------------------------------------------------------------------------
# Parametric Plenum SDF & Curves
# ---------------------------------------------------------------------------

def plenum_area_scale(x: float, params: dict) -> float:
    p = params["plenum"]
    x0 = float(p["cyl1_end_x_mm"])
    x1 = float(p["cyl4_end_x_mm"])
    r_cyl1 = float(p["taper_cyl1_area_ratio"])
    r_split = p.get("split_x_area_ratio")
    if r_split is None:
        t = np.clip((x - x0) / (x1 - x0), 0.0, 1.0)
        return float(r_cyl1 + (1.0 - r_cyl1) * t)
    r_split = float(r_split)
    x_split = float(params.get("center_split", {}).get("split_x_mm", 0.0))
    if p.get("taper_curve_smooth", False) and (x0 < x_split < x1) and (r_cyl1 < r_split < 1.0):
        t = float(np.clip((x - x0) / (x1 - x0), 0.0, 1.0))
        t_s = (x_split - x0) / (x1 - x0)
        exponent = math.log((1.0 - r_split) / (1.0 - r_cyl1)) / math.log(1.0 - t_s)
        return float(r_cyl1 + (1.0 - r_cyl1) * (1.0 - (1.0 - t) ** exponent))
    if x <= x_split:
        t = np.clip((x - x0) / (x_split - x0), 0.0, 1.0)
        return float(r_cyl1 + (r_split - r_cyl1) * t)
    t = np.clip((x - x_split) / (x1 - x_split), 0.0, 1.0)
    return float(r_split + (1.0 - r_split) * t)


def _rounded_rect_sdf_2d(y: float, z: float, w: float, h: float, r: float) -> float:
    r_c = min(r, 0.5 * min(w, h) - 1e-3)
    qx = abs(y) - (0.5 * w - r_c)
    qy = abs(z) - (0.5 * h - r_c)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r_c


def _plenum_sdf(pt: np.ndarray, params: dict, use_outer: bool) -> float:
    p = params["plenum"]
    wall = float(p["wall_thickness_mm"]) if use_outer else 0.0
    w_base = float(p["inner_width_y_mm"]) + 2.0 * wall
    h_base = float(p["inner_height_z_mm"]) + 2.0 * wall
    r_base = float(p["inner_corner_radius_mm"]) + wall
    x_clamped = float(np.clip(pt[0], p["cyl1_end_x_mm"], p["cyl4_end_x_mm"]))
    scale = math.sqrt(plenum_area_scale(x_clamped, params))
    return _rounded_rect_sdf_2d(float(pt[1]), float(pt[2]), w_base * scale, h_base * scale, r_base * scale)


def _plenum_sdf_and_normal(pt: np.ndarray, params: dict, use_outer: bool) -> tuple[float, np.ndarray]:
    d0 = _plenum_sdf(pt, params, use_outer)
    eps = 0.2
    g = np.array(
        [
            (_plenum_sdf(pt + np.array([eps, 0.0, 0.0]), params, use_outer) - d0) / eps,
            (_plenum_sdf(pt + np.array([0.0, eps, 0.0]), params, use_outer) - d0) / eps,
            (_plenum_sdf(pt + np.array([0.0, 0.0, eps]), params, use_outer) - d0) / eps,
        ],
        dtype=np.float64,
    )
    n_len = float(np.linalg.norm(g))
    if n_len < 1e-8:
        return d0, np.array([0.0, -1.0, 0.0], dtype=np.float64)
    return d0, g / n_len


def plenum_outer_sdf_and_normal(pt: np.ndarray, params: dict) -> tuple[float, np.ndarray]:
    return _plenum_sdf_and_normal(pt, params, use_outer=True)


def plenum_inner_sdf_and_normal(pt: np.ndarray, params: dict) -> tuple[float, np.ndarray]:
    return _plenum_sdf_and_normal(pt, params, use_outer=False)


def build_plenum_loft(params: dict, is_inner: bool) -> md.Manifold:
    """Build either the outer plenum shell or inner plenum cavity with Cyl 1 ellipsoidal dome."""
    p = params["plenum"]
    wall = p["wall_thickness_mm"]
    w_base = p["inner_width_y_mm"] + (0.0 if is_inner else 2.0 * wall)
    h_base = p["inner_height_z_mm"] + (0.0 if is_inner else 2.0 * wall)
    r_base = p["inner_corner_radius_mm"] + (0.0 if is_inner else wall)
    n_pts = p["profile_segments"]

    x_dome_tip = p["cyl1_end_x_mm"] - (p["cyl1_dome_length_mm"] - (wall if is_inner else 0.0))
    x_cyl1 = p["cyl1_end_x_mm"]
    x_cyl4 = float(p["cyl4_end_x_mm"])

    rings: list[np.ndarray] = []
    dome_len = x_cyl1 - x_dome_tip
    dome_steps = int(p.get("cyl1_dome_steps", 44))
    thetas = np.linspace(0.04, math.pi * 0.5, dome_steps, endpoint=False)
    s_cyl1 = math.sqrt(p["taper_cyl1_area_ratio"])
    for th in thetas:
        x = x_cyl1 - dome_len * math.cos(th)
        ds = math.sin(th) * s_cyl1
        uv = rounded_rect_points(w_base * ds, h_base * ds, r_base * ds, n_pts)
        rings.append(np.column_stack([np.full(n_pts, x), uv[:, 0], uv[:, 1]]))

    xs = np.linspace(x_cyl1, x_cyl4, p["axial_segments"])
    x_split = float(params.get("center_split", {}).get("split_x_mm", 0.0))
    if p.get("split_x_area_ratio") is not None and x_cyl1 < x_split < x_cyl4:
        if not np.any(np.isclose(xs, x_split, atol=1e-4)):
            xs = np.sort(np.append(xs, x_split))
    for x in xs:
        s = math.sqrt(plenum_area_scale(float(x), params))
        uv = rounded_rect_points(w_base * s, h_base * s, r_base * s, n_pts)
        rings.append(np.column_stack([np.full(n_pts, float(x)), uv[:, 0], uv[:, 1]]))

    solid = trimesh_to_manifold(loft_closed_solid(rings))
    cfg = p.get("rear_wall_flow_guide")
    if is_inner and cfg is not None:
        mesh = manifold_to_trimesh(solid)
        xyz = mesh.vertices.copy()
        start, end = float(cfg["blend_x_mm"][0]), float(cfg["blend_x_mm"][1])
        axial = np.clip((xyz[:, 0] - start) / (end - start), 0.0, 1.0)
        firewall = np.clip((xyz[:, 1] + 6.0) / 54.0, 0.0, 1.0)
        weight = (np.sin(np.pi * axial) ** 2) * (firewall ** 2) * (3.0 - 2.0 * firewall)
        xyz[:, 1] -= float(cfg["depth_mm"]) * weight
        mesh.vertices = xyz
        solid = trimesh_to_manifold(mesh)
    return solid


def bezier_point_and_tangent(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, t: float):
    u = 1.0 - t
    pt = (u**3) * p0 + 3 * (u**2) * t * p1 + 3 * u * (t**2) * p2 + (t**3) * p3
    tan = 3 * (u**2) * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * (t**2) * (p3 - p2)
    return pt, tan


def tb_neck_bezier_points(params: dict) -> tuple[np.ndarray, ...]:
    """
    Return cubic-Bezier control points and endpoints for the 3D swept TB neck.
    Sweeps forward (-Y, toward head/charge pipe) and upward (+Z) from cyl4_end_x_mm.
    """
    tb = params["throttle_body"]
    pl = params["plenum"]
    x_start = float(pl["cyl4_end_x_mm"])
    p_start = np.array([x_start, 0.0, 0.0])

    if "forward_toward_head_deg" in tb:
        yaw = math.radians(float(tb["forward_toward_head_deg"]))
        pitch = math.radians(float(tb.get("upward_pitch_deg", 0.0)))
        tb_axis = np.array([math.cos(yaw) * math.cos(pitch), -math.sin(yaw) * math.cos(pitch), math.sin(pitch)])
        tb_axis /= np.linalg.norm(tb_axis)
        off = np.asarray(tb["flange_back_offset_mm"], dtype=np.float64)
        p_flange_back = p_start + off
        chord_scale_0 = 0.42
    else:
        cant_rad = math.radians(float(tb["forward_cant_deg"]))
        tb_axis = np.array([math.cos(cant_rad), math.sin(cant_rad), 0.0])
        p_flange_back = p_start + tb_axis * float(tb["neck_length_mm"])
        chord_scale_0 = 0.38

    p_flange_face = p_flange_back + tb_axis * float(tb["flange_thickness_mm"])
    p_neck_end = p_flange_back + tb_axis * 4.0
    chord = float(np.linalg.norm(p_neck_end - p_start))
    c0 = p_start + np.array([1.0, 0.0, 0.0]) * (chord_scale_0 * chord)
    c1 = p_neck_end - tb_axis * (chord_scale_0 * chord)
    return p_start, c0, c1, p_neck_end, p_flange_back, p_flange_face, tb_axis


def _runner_sweep_cfg(x_center: float, params: dict) -> dict:
    """Return runner sweep dict with per-cylinder `entry_sweep_overrides` applied."""
    r_cfg = params["runners"]
    sw = r_cfg["sweep"]
    overrides = r_cfg.get("entry_sweep_overrides") or {}
    if not overrides:
        return sw
    cyl_idx = min(range(len(r_cfg["center_x_mm"])), key=lambda idx: abs(float(r_cfg["center_x_mm"][idx]) - float(x_center)))
    ov = overrides.get(str(cyl_idx + 1))
    return {**sw, **ov} if ov else sw


def runner_bezier_points(x_center: float, params: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (p_bm_tip, inlet_dir, p0, p1, p2, p3) for a dropped-plenum rising runner at `x_center`."""
    r_cfg = params["runners"]
    sp = r_cfg["spigot"]
    sw = _runner_sweep_cfg(x_center, params)
    bm = r_cfg["bellmouth"]
    wall_flush = bool(bm.get("wall_flush_bellmouth", False))
    cyl_idx = min(range(len(r_cfg["center_x_mm"])), key=lambda idx: abs(r_cfg["center_x_mm"][idx] - x_center))
    scoop_angles = bm.get("axial_entry_angles_deg", [0.0, 0.0, 0.0, 0.0])
    alpha_x_deg = float(scoop_angles[cyl_idx]) if (wall_flush and cyl_idx < len(scoop_angles)) else 0.0
    ax_rad = math.radians(alpha_x_deg)
    el_rad = math.radians(float(sw.get("entry_elevation_deg", 32.0)))

    # Positive +Z component rises from dropped Z=0 plenum toward Z=+68 mm boots
    inlet_dir = np.array([
        -math.sin(ax_rad),
        -math.cos(el_rad) * math.cos(ax_rad),
        math.sin(el_rad) * math.cos(ax_rad),
    ])
    s_x = math.sqrt(plenum_area_scale(x_center, params))
    y_plenum_front_in = -0.5 * float(params["plenum"]["inner_width_y_mm"]) * s_x
    z_entry = float(sw.get("plenum_entry_z_mm", 10.0)) * s_x
    p_bm_tip = np.array([x_center + 14.0 * math.sin(ax_rad), y_plenum_front_in + 9.0, z_entry])
    p0 = p_bm_tip + inlet_dir * 18.0
    sweep_end_y = float(sp["tip_y_mm"]) + float(sp["land_length_mm"])
    p3 = np.array([x_center, sweep_end_y, float(sp["center_z_mm"])])
    p1 = p0 + inlet_dir * 30.0
    p2 = p3 + np.array([0.0, 38.0, 0.0])
    return p_bm_tip, inlet_dir, p0, p1, p2, p3


# ---------------------------------------------------------------------------
# Sub-Assemblies
# ---------------------------------------------------------------------------

def build_single_runner_components(x_center: float, params: dict) -> dict[str, md.Manifold]:
    """
    Build one runner's outer skin (with C^inf conformal root fillet), optional protruding
    bellmouth outer, and continuous conformal quarter-circle bellmouth inner bore.
    """
    r_cfg = params["runners"]
    sp = r_cfg["spigot"]
    sw = _runner_sweep_cfg(x_center, params)
    bm = r_cfg["bellmouth"]
    n_pts = sw["profile_segments"]
    wall = sp["wall_thickness_mm"]

    sp_w_out = sp["outer_width_mm"]
    sp_h_out = sp["outer_height_mm"]
    sp_r_out = sp["corner_radius_mm"]
    sp_w_in = sp_w_out - 2.0 * wall
    sp_h_in = sp_h_out - 2.0 * wall
    sp_r_in = sp_r_out - wall

    wall_flush = bool(bm.get("wall_flush_bellmouth", False))
    entry_d = sw["plenum_entry_diameter_mm"]
    entry_w_in = (entry_d + 0.4) if wall_flush else entry_d
    entry_h_in = (entry_d - 4.2) if wall_flush else (entry_d - 6.0)
    entry_r_in = entry_h_in * 0.48
    entry_wall = max(wall, 7.5)
    entry_w_out = entry_w_in + 2.0 * entry_wall
    entry_h_out = entry_h_in + 2.0 * entry_wall

    tip_y = sp["tip_y_mm"]
    sweep_end_y = tip_y + sp["land_length_mm"]
    sp_z = sp["center_z_mm"]

    p_bm_tip, inlet_dir, p0, p1, p2, p3 = runner_bezier_points(x_center, params)
    throat_len = float(np.linalg.norm(p0 - p_bm_tip))

    up_hint = np.array([0.0, 0.0, 1.0])
    n_loft = sw["loft_segments"]
    bm_flare = bm["flare_radial_mm"]
    s_x = math.sqrt(plenum_area_scale(x_center, params))

    def _sdf_fillet_ring(
        ring_pts: np.ndarray,
        uv: np.ndarray,
        tangent: np.ndarray,
        sdf_fn,
        r_base_arr: np.ndarray | float,
        f_wt: float,
        inner_mode: bool,
    ) -> np.ndarray:
        if f_wt <= 1e-4:
            return ring_pts
        t_hat = tangent / np.linalg.norm(tangent)
        u_ax = np.cross(up_hint, t_hat)
        if np.linalg.norm(u_ax) < 1e-6:
            u_ax = np.array([1.0, 0.0, 0.0])
        u_ax /= np.linalg.norm(u_ax)
        v_ax = np.cross(t_hat, u_ax)
        v_ax /= np.linalg.norm(v_ax)

        out = ring_pts.copy()
        for idx in range(len(out)):
            r_loc = float(r_base_arr[idx]) if isinstance(r_base_arr, np.ndarray) else float(r_base_arr)
            p_base = out[idx]
            d, n_pl = sdf_fn(p_base, params)
            if d >= r_loc:
                continue
            n_rad = uv[idx, 0] * u_ax + uv[idx, 1] * v_ax
            nr_len = float(np.linalg.norm(n_rad))
            if nr_len < 1e-6:
                continue
            n_rad /= nr_len
            t_surf = n_rad - float(np.dot(n_rad, n_pl)) * n_pl
            ts_len = float(np.linalg.norm(t_surf))
            t_surf = (t_surf / ts_len) if ts_len > 1e-6 else n_rad

            if inner_mode:
                if d >= 0.0:
                    u_c = 1.0 - d / r_loc
                    delta_t = f_wt * r_loc * (1.0 - math.sqrt(max(0.0, 1.0 - u_c * u_c)))
                    p_tang = p_base + delta_t * t_surf
                    d_tang, n_tang = sdf_fn(p_tang, params)
                    d_target = d - f_wt * 0.25 * (u_c**3)
                else:
                    delta_t = f_wt * (r_loc + 0.35 * (-d))
                    p_tang = p_base + delta_t * t_surf
                    d_tang, n_tang = sdf_fn(p_tang, params)
                    d_target = d - 0.25 * f_wt
            else:
                u_c = float(np.clip(1.0 - max(d, 0.0) / r_loc, 0.0, 1.0))
                fade_in = float(np.clip((d + 6.0) / 6.0, 0.0, 1.0))
                fade_in = f_wt * fade_in * fade_in * (3.0 - 2.0 * fade_in)
                delta_t = fade_in * r_loc * (1.0 - math.sqrt(max(0.0, 1.0 - (0.82 * u_c) ** 2)))
                p_tang = p_base + delta_t * t_surf
                d_tang, n_tang = sdf_fn(p_tang, params)
                d_target = d - fade_in * 0.45 * u_c
            out[idx] = p_tang + (d_target - d_tang) * n_tang
        return out

    # 1) Outer runner skin
    outer_rings: list[np.ndarray] = []
    r_f_out = float(bm.get("exterior_fillet_z_mm", 13.5)) * (0.85 + 0.15 * s_x)
    uv_entry_out = ellipse_points(entry_w_out, entry_h_out, n_pts)
    for s_dist in np.linspace(-4.0, throat_len, 32):
        ring = ring_frame_points(p_bm_tip + inlet_dir * float(s_dist), inlet_dir, up_hint, uv_entry_out)
        outer_rings.append(_sdf_fillet_ring(ring, uv_entry_out, inlet_dir, plenum_outer_sdf_and_normal, r_f_out, 1.0, False))

    for k in range(1, n_loft + 1):
        t = k / n_loft
        pt, tan = bezier_point_and_tangent(p0, p1, p2, p3, t)
        s_t = 0.5 - 0.5 * math.cos(math.pi * t)
        uv = ellipse_points(entry_w_out + (sp_w_out - entry_w_out) * s_t, entry_h_out + (sp_h_out - entry_h_out) * s_t, n_pts)
        ring = ring_frame_points(pt, tan, up_hint, uv)
        if t < 0.42:
            f_wt = 0.5 + 0.5 * math.cos(math.pi * (t / 0.42))
            ring = _sdf_fillet_ring(ring, uv, tan, plenum_outer_sdf_and_normal, r_f_out, f_wt, False)
        outer_rings.append(ring)

    # Straight spigot land + crowned retention bead + tip chamfer
    bead_h = sp["retention_bead_height_mm"]
    bead_w = sp["retention_bead_width_mm"]
    y_bead_start = tip_y + sp["retention_bead_offset_from_tip_mm"]
    y_bead_end = y_bead_start + bead_w
    spigot_stations: list[tuple[float, float]] = [(float(y_s), 0.0) for y_s in np.linspace(sweep_end_y, y_bead_end, 12)[1:]]
    for b_idx in range(1, 20):
        frac = b_idx / 20.0
        spigot_stations.append((y_bead_end - frac * bead_w, bead_h * math.sin(math.pi * frac)))
    spigot_stations.extend([(y_bead_start, 0.0), (tip_y + 0.8, 0.0), (tip_y, -0.8)])
    tan_sp = np.array([0.0, -1.0, 0.0])
    for y_pos, dr in spigot_stations:
        uv = ellipse_points(sp_w_out + 2.0 * dr, sp_h_out + 2.0 * dr, n_pts)
        outer_rings.append(ring_frame_points(np.array([x_center, y_pos, sp_z]), tan_sp, up_hint, uv))

    outer_solid = trimesh_to_manifold(loft_closed_solid(outer_rings))

    # 2) Internal velocity-stack bellmouth outer solid (when protruding inside plenum)
    bellmouth_outer = None
    bm_len = bm["protrusion_into_plenum_mm"]
    bm_wall = bm["wall_thickness_mm"]
    if not wall_flush:
        bm_rings: list[np.ndarray] = []
        p_bm_anchor = p0 + inlet_dir * 10.0
        bm_total_len = float(np.linalg.norm(p_bm_anchor - p_bm_tip))
        for k in range(21):
            s_dist = (k / 20.0) * bm_total_len
            u_b = float(np.clip(s_dist / bm_len, 0.0, 1.0))
            inner_flare = bm_flare * ((1.0 - u_b) ** 2)
            w_o = entry_w_in + 2.0 * inner_flare + 2.0 * bm_wall - (2.2 if k == 0 else 0.0)
            h_o = entry_h_in + 2.0 * inner_flare + 2.0 * bm_wall - (2.2 if k == 0 else 0.0)
            r_o = entry_r_in + inner_flare + bm_wall - (1.1 if k == 0 else 0.0)
            bm_rings.append(ring_frame_points(p_bm_tip + inlet_dir * float(s_dist), inlet_dir, up_hint, rounded_rect_points(w_o, h_o, r_o, n_pts)))
        bellmouth_outer = trimesh_to_manifold(loft_closed_solid(bm_rings))

    # 3) Conformal internal bellmouth inner bore (tooth-free quarter-circle blend)
    bore_rings: list[np.ndarray] = []
    if wall_flush:
        angles = np.linspace(0.0, 2.0 * math.pi, n_pts, endpoint=False)
        cos_a = np.cos(angles)
        sin_a = np.sin(angles)
        # Preserve >= 5.0 mm roof shoulder and >= 5.5 mm Cyl 1 outer wall while eliminating Cyl 3/4 acute -u internal lips
        r_in_arr = (5.0 + 2.4 * np.maximum(0.0, -cos_a) * (1.0 if x_center > 0 else 0.0)) * (0.88 + 0.12 * s_x) * (1.0 - 0.50 * np.maximum(0.0, sin_a))
        uv_entry_in = ellipse_points(entry_w_in, entry_h_in, n_pts)
        for s_dist in np.linspace(-4.5, throat_len, 42):
            ring = ring_frame_points(p_bm_tip + inlet_dir * float(s_dist), inlet_dir, up_hint, uv_entry_in)
            bore_rings.append(_sdf_fillet_ring(ring, uv_entry_in, inlet_dir, plenum_inner_sdf_and_normal, r_in_arr, 1.0, True))
        for k in range(1, n_loft + 1):
            t = k / n_loft
            pt, tan = bezier_point_and_tangent(p0, p1, p2, p3, t)
            s_t = 0.5 - 0.5 * math.cos(math.pi * t)
            uv = ellipse_points(entry_w_in + (sp_w_in - entry_w_in) * s_t, entry_h_in + (sp_h_in - entry_h_in) * s_t, n_pts)
            ring = ring_frame_points(pt, tan, up_hint, uv)
            if t < 0.28:
                f_wt = 0.5 + 0.5 * math.cos(math.pi * (t / 0.28))
                ring = _sdf_fillet_ring(ring, uv, tan, plenum_inner_sdf_and_normal, r_in_arr, f_wt, True)
            bore_rings.append(ring)
    else:
        for s_dist in np.linspace(-3.5, throat_len - 0.8, 17):
            flare_r = bm_flare + (-s_dist) * 0.85 if s_dist < 0.0 else bm_flare * ((1.0 - float(np.clip(s_dist / bm_len, 0.0, 1.0))) ** 2)
            uv = rounded_rect_points(entry_w_in + 2.0 * flare_r, entry_h_in + 2.0 * flare_r, entry_r_in + flare_r, n_pts)
            bore_rings.append(ring_frame_points(p_bm_tip + inlet_dir * float(s_dist), inlet_dir, up_hint, uv))
        for k in range(1, n_loft + 1):
            t = k / n_loft
            pt, tan = bezier_point_and_tangent(p0, p1, p2, p3, t)
            s_t = 0.5 - 0.5 * math.cos(math.pi * t)
            w, h, r = entry_w_in + (sp_w_in - entry_w_in) * s_t, entry_h_in + (sp_h_in - entry_h_in) * s_t, entry_r_in + (sp_r_in - entry_r_in) * s_t
            bore_rings.append(ring_frame_points(pt, tan, up_hint, rounded_rect_points(w, h, r, n_pts)))

    bore_rings.append(ring_frame_points(np.array([x_center, tip_y - 6.0, sp_z]), tan_sp, up_hint, ellipse_points(sp_w_in, sp_h_in, n_pts) if wall_flush else rounded_rect_points(sp_w_in, sp_h_in, sp_r_in, n_pts)))
    inner_bore = trimesh_to_manifold(loft_closed_solid(bore_rings))

    return {"outer": outer_solid, "bellmouth_outer": bellmouth_outer, "inner_bore": inner_bore}


def eased_progress(t: float, start: float, end: float) -> float:
    """Integrate two cubic endpoint rate ramps and a constant middle rate."""
    if not (start > 0 and end > 0 and start + end <= 1):
        raise ValueError("Transition endpoint widths must be positive and total at most one")
    if t <= 0:
        return 0.0
    if t >= 1:
        return 1.0
    integral = 1.0 - (start + end) / 2.0
    if t < start:
        u = t / start
        return start * (u**3 - 0.5 * u**4) / integral
    if t > 1.0 - end:
        u = (1.0 - t) / end
        return 1.0 - end * (u**3 - 0.5 * u**4) / integral
    return (t - start / 2.0) / integral


def throttle_mounting_frame(axis: np.ndarray, tb: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Use firewall-positive U and hood-positive V on the throttle flange."""
    u = np.cross([0.0, 0.0, 1.0], axis)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    bore_u, bore_v = tb.get("bore_from_bolt_grid_uv_mm", [0.0, 0.0])
    grid_offset = -bore_u * u - bore_v * v
    return u, v, grid_offset


def deck_seal_land(params: dict, tb_parts: dict) -> tuple[dict, dict]:
    """Add local radial bore-edge support behind the narrowest portion of the factory throttle gasket."""
    body = params["throttle_body"]
    cfg = body["iacv_flange_feed"]
    face, axis = tb_parts["flange_face_center"], tb_parts["tb_axis"]
    u, v, offset = throttle_mounting_frame(axis, body)
    radius = body["bore_diameter_mm"] / 2.0
    center = np.asarray(body["bore_from_bolt_grid_uv_mm"], dtype=np.float64)
    first, divider = cfg["visible_throttle_seal_centerlines_uv_mm"]
    seal = LineString([*first, first[0]]).union(LineString(divider))
    band = seal.buffer(1.60)
    directions = ellipse_points(2.0, 2.0, 480)
    origin = Point(center)
    cut_radii = []
    for direction in directions:
        ray = LineString([center, center + radius * direction])
        crossing = ray.intersection(band)
        cut_radii.append(radius if crossing.is_empty else origin.distance(crossing))
    cut_radii_arr = np.asarray(cut_radii, dtype=np.float64)
    axes = np.stack((u, v))
    depths = np.r_[-2.25, np.linspace(0.0, 5.5, 45), 5.7]
    rings = []
    for depth in depths:
        fade = eased_progress((float(depth) - 1.0) / 4.5, 0.24, 0.24)
        radii = cut_radii_arr + fade * (radius + 0.03 - cut_radii_arr)
        rings.append(face + offset - float(depth) * axis + (center + radii[:, None] * directions) @ axes)
    opening = trimesh_to_manifold(loft_closed_solid(rings))
    stock = make_cylinder_along(face + 2.2 * axis, face - 5.58 * axis, radius + 1.0, 160)
    support = stock - opening
    trimmed = {**tb_parts, "tb_bore": tb_parts["tb_bore"] - support, "cutters": tb_parts["cutters"] - support}
    area_loss = float(ShapelyPolygon(radius * directions).area - ShapelyPolygon(cut_radii_arr[:, None] * directions).area)
    measure = {
        "max_local_radial_inset_mm": float(radius - cut_radii_arr.min()),
        "face_opening_area_reduction_mm2": area_loss,
        "requested_photo_seal_land_mm": 1.60,
    }
    return trimmed, measure


def flush_flange_blend(params: dict, tb_parts: dict) -> tuple[dict, dict]:
    """Confine the round flange-back blend inside the square throttle flange profile."""
    cfg = params["throttle_body"]
    face, axis = tb_parts["flange_face_center"], tb_parts["tb_axis"]
    u, v, offset = throttle_mounting_frame(axis, cfg)
    frame = np.stack((u, v, axis))
    origin = face + offset
    w, h, r = (float(cfg[k]) for k in ("flange_width_mm", "flange_height_mm", "flange_corner_radius_mm"))
    thickness = float(cfg["flange_thickness_mm"])
    start, stop, fade_end = thickness - 2.5, thickness + 10.0, thickness + 17.0

    def ring(depth: float) -> np.ndarray:
        extra = 48.0 * eased_progress((depth - stop) / (fade_end - stop), 0.35, 0.35)
        section = rounded_rect_points(w + 0.012 + 2.0 * extra, h + 0.012 + 2.0 * extra, r + extra, 192)
        return origin - depth * axis + section @ frame[:2]

    envelope = trimesh_to_manifold(loft_closed_solid([
        ring(float(d)) for d in (start - 0.5, start, stop, *np.linspace(stop + 0.2, fade_end, 38), fade_end + 0.5)
    ]))
    original = tb_parts["outer"]
    fwd = original.trim_by_plane(axis, float(axis @ face) - start)
    aft = original.trim_by_plane(-axis, float(-axis @ face) + fade_end)
    revised = m_union([fwd, original ^ envelope, aft])
    removed = original - revised
    rem_vol = float(removed.volume())
    if rem_vol > 1e-2:
        keep_wall = float(removed.min_gap(tb_parts["tb_bore"], 25.0))
        assert keep_wall >= 4.5, (keep_wall, rem_vol)
    else:
        rem_vol = 0.0
        keep_wall = None
    return {**tb_parts, "outer": revised}, {
        "removed_exterior_mm3": rem_vol,
        "minimum_bore_wall_at_trim_mm": keep_wall,
        "measured_depth_behind_face_mm": [start, stop],
    }


def build_throttle_body_components(params: dict) -> dict[str, md.Manifold]:
    """Build swept 3D C1 cubic-Bezier TB neck, eased transition bell, eccentric 4-bolt flange & optional seal/blend."""
    tb = params["throttle_body"]
    pl = params["plenum"]
    wall = tb["neck_wall_thickness_mm"]
    bore_d = tb["bore_diameter_mm"]

    p_start, c0, c1, p_neck_end, p_flange_back, p_flange_face, tb_axis = tb_neck_bezier_points(params)
    pl_wall = pl["wall_thickness_mm"]
    pl_w_in, pl_h_in, pl_r_in = pl["inner_width_y_mm"], pl["inner_height_z_mm"], pl["inner_corner_radius_mm"]
    pl_w_out, pl_h_out, pl_r_out = pl_w_in + 2.0 * pl_wall, pl_h_in + 2.0 * pl_wall, pl_r_in + pl_wall

    n_pts = pl["profile_segments"]
    up_hint = np.array([0.0, 0.0, 1.0])
    u_ax, v_ax, grid_offset = throttle_mounting_frame(tb_axis, tb)

    s0 = math.sqrt(plenum_area_scale(float(p_start[0]) - 4.0, params))
    neck_out_rings = [ring_frame_points(p_start - np.array([2.0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]), up_hint, rounded_rect_points(pl_w_out - 0.12, pl_h_out - 0.12, pl_r_out - 0.06, n_pts))]
    neck_in_rings = [ring_frame_points(p_start - np.array([4.0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]), up_hint, rounded_rect_points(pl_w_in * s0, pl_h_in * s0, pl_r_in * s0, n_pts))]

    blend = tb.get("codex_neck_blend")
    n_steps = int(blend["loft_stations"]) if blend else 56
    x_dir = np.array([1.0, 0.0, 0.0])
    theta = math.acos(float(np.clip(x_dir @ tb_axis, -1.0, 1.0)))
    turn_dir = tb_axis - (x_dir @ tb_axis) * x_dir
    if np.linalg.norm(turn_dir) > 1e-12:
        turn_dir /= np.linalg.norm(turn_dir)
    for k in range(n_steps + 1):
        t = k / n_steps
        pos, _tan = bezier_point_and_tangent(p_start, c0, c1, p_neck_end, t)
        if blend:
            s_t = eased_progress(t / blend["round_at_t"], *blend["taper_rate_ramps"])
            b_start, b_end = blend["turn_interval_t"]
            s_rot = eased_progress((t - b_start) / (b_end - b_start), *blend["turn_rate_ramps"])
            angle = theta * s_rot
            nrm_frame = math.cos(angle) * x_dir + math.sin(angle) * turn_dir
        else:
            s_t = 0.5 - 0.5 * math.cos(math.pi * min(t / 0.86, 1.0))
            s_rot = 0.5 - 0.5 * math.cos(math.pi * float(np.clip((t - 0.08) / 0.92, 0.0, 1.0)))
            nrm_frame = (1.0 - s_rot) * x_dir + s_rot * tb_axis
            nrm_frame /= np.linalg.norm(nrm_frame)
        neck_out_rings.append(ring_frame_points(
            pos, nrm_frame, up_hint,
            rounded_rect_points(pl_w_out + (bore_d + 2.0 * wall - pl_w_out) * s_t, pl_h_out + (bore_d + 2.0 * wall - pl_h_out) * s_t, pl_r_out + ((bore_d + 2.0 * wall) * 0.5 - pl_r_out) * s_t, n_pts),
        ))
        neck_in_rings.append(ring_frame_points(
            pos, nrm_frame, up_hint,
            rounded_rect_points(pl_w_in + (bore_d - pl_w_in) * s_t, pl_h_in + (bore_d - pl_h_in) * s_t, pl_r_in + (bore_d * 0.5 - pl_r_in) * s_t, n_pts),
        ))

    neck_in_rings.append(ring_frame_points(p_flange_face + tb_axis * 6.0, tb_axis, up_hint, rounded_rect_points(bore_d, bore_d, bore_d * 0.5, n_pts)))
    neck_outer = trimesh_to_manifold(loft_closed_solid(neck_out_rings))
    tb_bore = trimesh_to_manifold(loft_closed_solid(neck_in_rings))

    fl_w, fl_h, fl_r = float(tb["flange_width_mm"]), float(tb["flange_height_mm"]), float(tb["flange_corner_radius_mm"])
    fl_ch = float(tb.get("flange_back_chamfer_mm", 2.0))
    fl_rings = []
    for th in np.linspace(0.0, 0.5 * math.pi, 10):
        ax_off = fl_ch * (1.0 - math.cos(th))
        inset = fl_ch * (1.0 - math.sin(th))
        fl_rings.append(ring_frame_points(p_flange_back + grid_offset + tb_axis * ax_off, tb_axis, up_hint, rounded_rect_points(fl_w - 2.0 * inset, fl_h - 2.0 * inset, max(fl_r - inset, 1.0), 128)))
    fl_rings.append(ring_frame_points(p_flange_face + grid_offset, tb_axis, up_hint, rounded_rect_points(fl_w, fl_h, fl_r, 128)))
    outer_pieces = [neck_outer, trimesh_to_manifold(loft_closed_solid(fl_rings))]

    bf_ax = float(tb.get("flange_back_fillet_axial_mm", 10.0))
    if bf_ax > 0.0:
        angles_b = np.linspace(0.0, 2.0 * math.pi, 160, endpoint=False)
        r_start = 0.5 * (bore_d + 2.0 * wall) - 0.4
        # Clamp bellmouth outer radius inside the inset flat back face of the eccentric square flange
        e1 = np.cross(up_hint, tb_axis)
        e1 = e1 / np.linalg.norm(e1)
        e2 = np.cross(tb_axis, e1)
        e2 = e2 / np.linalg.norm(e2)
        go_2d = np.array([float(grid_offset @ e1), float(grid_offset @ e2)])
        fl_back_poly = ShapelyPolygon(
            rounded_rect_points(fl_w - 2.0 * (fl_ch + 0.6), fl_h - 2.0 * (fl_ch + 0.6), max(fl_r - fl_ch - 0.6, 1.0), 128) + go_2d
        )
        r_end_raw = np.empty_like(angles_b)
        for i_a, ang in enumerate(angles_b):
            ray = LineString([(0.0, 0.0), (100.0 * math.cos(ang), 100.0 * math.sin(ang))])
            hit = ray.intersection(fl_back_poly.exterior)
            r_lim = float(Point(0.0, 0.0).distance(hit)) if not hit.is_empty else 44.4
            r_end_raw[i_a] = min(44.4 + 1.6 * math.cos(4.0 * ang), r_lim)
        # Periodic 5-point smoothing so clamped-to-free transitions are C2 continuous
        r_end_theta = np.maximum(
            r_start + 0.5,
            0.2 * sum(np.roll(r_end_raw, k) for k in (-2, -1, 0, 1, 2)),
        )
        bell_peak = 1.0 - math.sqrt(1.0 - 0.94**2)
        bell_rings = []
        for k in range(28):
            u = k / 27.0
            fac = (1.0 - math.sqrt(max(0.0, 1.0 - (0.94 * u) ** 2))) / bell_peak
            rk = r_start + (r_end_theta - r_start) * fac
            bell_rings.append(ring_frame_points(p_flange_back - tb_axis * (bf_ax * (1.0 - u)), tb_axis, up_hint, np.column_stack([rk * np.cos(angles_b), rk * np.sin(angles_b)])))
        bell_rings.append(ring_frame_points(p_flange_back + tb_axis * 2.0, tb_axis, up_hint, np.column_stack([r_end_theta * np.cos(angles_b), r_end_theta * np.sin(angles_b)])))
        outer_pieces.append(trimesh_to_manifold(loft_closed_solid(bell_rings)))

    cutters: list[md.Manifold] = [tb_bore]
    bx, by, b_rad = tb["bolt_spacing_x_mm"] * 0.5, tb["bolt_spacing_y_mm"] * 0.5, tb["bolt_hole_diameter_mm"] * 0.5
    socket_relief = tb.get("socket_relief")
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pt_c = p_flange_back + grid_offset + u_ax * (sx * bx) + v_ax * (sy * by)
            cutters.append(make_cylinder_along(pt_c - tb_axis * 2.0, pt_c + tb_axis * (tb["flange_thickness_mm"] + 3.0), b_rad, segments=64))
            if socket_relief and [sx, sy] == socket_relief["bolt_uv_signs"]:
                cutters.append(make_cylinder_along(
                    pt_c - float(socket_relief["reach_mm"]) * tb_axis,
                    pt_c - float(socket_relief["seat_land_mm"]) * tb_axis,
                    float(socket_relief["radius_mm"]),
                    segments=72,
                ))

    og = tb["oring_groove"]
    if og["enabled"]:
        r_in_g = og["inner_diameter_mm"] * 0.5
        r_out_g = r_in_g + og["width_mm"]
        depth_g = og["depth_mm"]
        outer_g = make_cylinder_along(p_flange_face - tb_axis * depth_g, p_flange_face + tb_axis * 1.0, r_out_g, segments=128)
        inner_g = make_cylinder_along(p_flange_face - tb_axis * (depth_g + 1.0), p_flange_face + tb_axis * 2.0, r_in_g, segments=128)
        cutters.append(outer_g - inner_g)

    tb_out = {"outer": m_union(outer_pieces), "tb_bore": tb_bore, "cutters": m_union(cutters), "flange_face_center": p_flange_face, "tb_axis": tb_axis}
    if tb.get("iacv_flange_feed") and tb["iacv_flange_feed"].get("visible_throttle_seal_centerlines_uv_mm"):
        tb_out, seal_land = deck_seal_land(params, tb_out)
        tb_out["seal_land_support"] = seal_land
    if tb.get("flush_back_blend_to_flange_profile", False) or tb.get("iacv_flange_feed"):
        tb_out, blend_info = flush_flange_blend(params, tb_out)
        tb_out["flange_back_blend"] = blend_info
    return tb_out


def build_center_split_flange_and_cutters(params: dict) -> dict:
    """Build center split flange at X=0 with spot-faces, dowels, and left-half Viton O-ring groove."""
    cs, pl = params["center_split"], params["plenum"]
    x_split = cs["split_x_mm"]
    s = math.sqrt(plenum_area_scale(x_split, params))
    wall = pl["wall_thickness_mm"]
    w_in, h_in, r_in = pl["inner_width_y_mm"] * s, pl["inner_height_z_mm"] * s, pl["inner_corner_radius_mm"] * s
    w_out, h_out = w_in + 2.0 * wall, h_in + 2.0 * wall

    ext = cs["flange_radial_extension_mm"]
    w_fl, h_fl, r_fl = w_out + 2.0 * ext, h_out + 2.0 * ext, cs["flange_outer_corner_radius_mm"]
    t_half = float(cs["flange_thickness_per_side_mm"])
    thick_total = 2.0 * t_half
    r_edge = float(cs.get("outer_rim_chamfer_mm", 2.5))

    n_fl = 160
    fl_stations: list[tuple[float, float]] = []
    if r_edge > 0.0:
        for th in np.linspace(0.0, 0.5 * math.pi, 9):
            fl_stations.append((x_split - t_half + r_edge * (1.0 - math.cos(th)), r_edge * (1.0 - math.sin(th))))
        for th in np.linspace(0.5 * math.pi, 0.0, 9):
            fl_stations.append((x_split + t_half - r_edge * (1.0 - math.cos(th)), r_edge * (1.0 - math.sin(th))))
    else:
        fl_stations = [(x_split - t_half, 0.0), (x_split + t_half, 0.0)]

    fl_rings = []
    for x_loc, inset in fl_stations:
        uv = rounded_rect_points(w_fl - 2.0 * inset, h_fl - 2.0 * inset, max(r_fl - inset, 2.0), n_fl)
        fl_rings.append(np.column_stack([np.full(n_fl, x_loc), uv[:, 0], uv[:, 1]]))
    flange_pieces = [trimesh_to_manifold(loft_closed_solid(fl_rings))]

    bf_rad, bf_ax = float(cs.get("back_fillet_radial_mm", 0.0)), float(cs.get("back_fillet_axial_mm", 0.0))
    if bf_rad > 0.0 and bf_ax > 0.0:
        col_peak = 1.0 - math.sqrt(1.0 - 0.95**2)
        for side_sign in (-1.0, 1.0):
            col_rings = []
            u_vals = np.linspace(0.0, 1.0, 28)
            xs_col = [x_split + side_sign * (t_half + bf_ax * (1.0 - u)) for u in u_vals]
            if side_sign > 0:
                xs_col, u_vals = list(reversed(xs_col)), list(reversed(u_vals))
            for x_loc, u in zip(xs_col, u_vals):
                s_loc = math.sqrt(plenum_area_scale(float(x_loc), params))
                fac = (1.0 - math.sqrt(max(0.0, 1.0 - (0.95 * float(u)) ** 2))) / col_peak
                dr = -1.2 + (bf_rad + 1.2) * fac
                uv = rounded_rect_points(pl["inner_width_y_mm"] * s_loc + 2.0 * (wall + dr), pl["inner_height_z_mm"] * s_loc + 2.0 * (wall + dr), pl["inner_corner_radius_mm"] * s_loc + wall + dr, n_fl)
                col_rings.append(np.column_stack([np.full(n_fl, float(x_loc)), uv[:, 0], uv[:, 1]]))
            x_anc = float(x_split + side_sign * (t_half - 1.5))
            s_anc = math.sqrt(plenum_area_scale(x_anc, params))
            uv_e = rounded_rect_points(pl["inner_width_y_mm"] * s_anc + 2.0 * (wall + bf_rad), pl["inner_height_z_mm"] * s_anc + 2.0 * (wall + bf_rad), pl["inner_corner_radius_mm"] * s_anc + wall + bf_rad, n_fl)
            ring_anchor = np.column_stack([np.full(n_fl, x_anc), uv_e[:, 0], uv_e[:, 1]])
            if side_sign < 0:
                col_rings.append(ring_anchor)
            else:
                col_rings.insert(0, ring_anchor)
            flange_pieces.append(trimesh_to_manifold(loft_closed_solid(col_rings)))

    flange_solid = m_union(flange_pieces)
    flange_ring = flange_solid - make_rounded_prism(w_in, h_in, r_in, thick_total + 2.0 * bf_ax + 6.0, segments=160, center=(x_split, 0.0, 0.0), axis="x")

    def perimeter_point(angle_deg: float, radial_offset_from_inner: float) -> tuple[float, float]:
        pts = rounded_rect_points(w_in, h_in, r_in, 720)
        angles = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
        idx = int(np.argmin(np.abs(((angles - (angle_deg % 360.0) + 180.0) % 360.0) - 180.0)))
        tang = pts[(idx + 1) % 720] - pts[(idx - 1) % 720]
        nrm = np.array([tang[1], -tang[0]])
        out = pts[idx] + (nrm / np.linalg.norm(nrm)) * radial_offset_from_inner
        return float(out[0]), float(out[1])

    cutters: list[md.Manifold] = []
    b_rad = cs["bolt_hole_diameter_mm"] * 0.5
    spot_radius = 6.5
    spot_start = t_half + 0.02
    spot_reach = t_half + max(bf_ax, 6.0) + 4.0
    bolt_centers = []
    for ang in cs["bolt_angles_deg"]:
        by, bz = perimeter_point(ang, wall + cs["bolt_radial_offset_mm"])
        bolt_centers.append((float(ang), by, bz))
        cutters.append(make_cylinder_along(np.array([x_split - thick_total * 0.65, by, bz]), np.array([x_split + thick_total * 0.65, by, bz]), b_rad, segments=64))
        cutters.append(make_cylinder_along(np.array([x_split - spot_reach, by, bz]), np.array([x_split - spot_start, by, bz]), spot_radius, segments=64))
        cutters.append(make_cylinder_along(np.array([x_split + spot_start, by, bz]), np.array([x_split + spot_reach, by, bz]), spot_radius, segments=64))

    p_rad = cs["dowel_pin_diameter_mm"] * 0.5
    for ang in cs["dowel_pin_angles_deg"]:
        py, pz = perimeter_point(ang, wall + cs["dowel_pin_radial_offset_mm"])
        cutters.append(make_cylinder_along(np.array([x_split - thick_total * 0.65, py, pz]), np.array([x_split + thick_total * 0.65, py, pz]), p_rad, segments=64))

    og_cut = None
    og = cs["oring_groove"]
    if og["enabled"]:
        r_mid, gw, gd = og["radial_offset_from_inner_wall_mm"], og["width_mm"], og["depth_mm"]
        d_in, d_out = r_mid - gw * 0.5, r_mid + gw * 0.5
        og_cut = make_rounded_prism(w_in + 2.0 * d_out, h_in + 2.0 * d_out, r_in + d_out, gd + 0.8, segments=160, center=(x_split - gd * 0.5 + 0.4, 0.0, 0.0), axis="x") - make_rounded_prism(w_in + 2.0 * d_in, h_in + 2.0 * d_in, r_in + d_in, gd + 2.0, segments=160, center=(x_split - gd * 0.5 + 0.4, 0.0, 0.0), axis="x")

    return {
        "flange_ring": flange_ring,
        "hole_cutters": m_union(cutters),
        "oring_cutter": og_cut,
        "bolt_centers": bolt_centers,
        "spot_radius_mm": spot_radius,
        "spot_start_mm": spot_start,
        "spot_reach_mm": spot_reach,
    }


def build_boss_pad_components(pad_cfg: dict, params: dict) -> tuple[md.Manifold, list[md.Manifold]]:
    """Build a low-profile, wide-skirted, radius-topped NPT vacuum/boost boss pad."""
    s_bp = math.sqrt(plenum_area_scale(pad_cfg["x_center_mm"], params))
    z_roof_in = params["plenum"]["inner_height_z_mm"] * 0.5 * s_bp
    z_top = z_roof_in + params["plenum"]["wall_thickness_mm"] + pad_cfg["pad_height_z_mm"] - 2.0
    z_bot = z_roof_in - 6.0

    xc, yc = float(pad_cfg["x_center_mm"]), float(pad_cfg["y_center_mm"])
    lx, wy = float(pad_cfg["length_x_mm"]), float(pad_cfg["width_y_mm"])
    fx, fy = float(pad_cfg.get("skirt_flare_x_mm", 12.0)), float(pad_cfg.get("skirt_flare_y_mm", 11.0))
    r_edge = min(float(pad_cfg.get("top_chamfer_mm", 2.2)), 2.2)

    z_collar, n_p = z_top - 2.8, 128
    pad_rings = []
    for k in range(22):
        u = k / 21.0
        cove = (1.0 - u) ** 2.2
        uv = rounded_rect_points(lx + 2.0 * fx * cove, wy + 2.0 * fy * cove, 6.5 + 8.5 * cove, n_p)
        pad_rings.append(np.column_stack([uv[:, 0] + xc, uv[:, 1] + yc, np.full(n_p, z_bot + (z_collar - z_bot) * u)]))
    for th in np.linspace(0.0, 0.5 * math.pi, 9):
        inset = r_edge * (1.0 - math.cos(th))
        uv_k = rounded_rect_points(lx - 2.0 * inset, wy - 2.0 * inset, max(6.5 - inset, 1.5), n_p)
        pad_rings.append(np.column_stack([uv_k[:, 0] + xc, uv_k[:, 1] + yc, np.full(n_p, (z_top - r_edge) + r_edge * math.sin(th))]))
    pad = trimesh_to_manifold(loft_closed_solid(pad_rings))

    diameters = pad_cfg.get("port_pilot_diameters_mm") or [pad_cfg["port_pilot_diameter_mm"]] * pad_cfg["port_count"]
    start_x = pad_cfg["x_center_mm"] - pad_cfg["port_spacing_x_mm"] * (pad_cfg["port_count"] - 1) * 0.5
    bores = [
        make_cylinder_along(np.array([start_x + idx * pad_cfg["port_spacing_x_mm"], yc, z_roof_in - 12.0]), np.array([start_x + idx * pad_cfg["port_spacing_x_mm"], yc, z_top + 4.0]), float(diameters[idx]) * 0.5, segments=64)
        for idx in range(pad_cfg["port_count"])
    ]
    return pad, bores


def build_iacv_components(params: dict) -> dict[str, md.Manifold]:
    """
    Build outward-flared 2-bolt Ford IACV pedestal on top of the plenum/TB junction:
      - Downstream port (-X): punches cleanly into plenum chamber.
      - Upstream metered supply port (+X): isolated blind pocket >= 4.5 mm above plenum/TB roof,
        intersected by a flat-faced +Y rear 1/4"-18 NPT (Ø11.1 mm) side tap.
    """
    iac, pl = params["throttle_body"]["iacv_mount"], params["plenum"]
    xc, yc, top_z = float(iac["x_center_mm"]), float(iac["y_center_mm"]), float(iac["top_z_mm"])
    port_half = float(iac["port_spacing_x_mm"]) * 0.5
    x_plenum_port, x_supply_port = xc - port_half, xc + port_half

    pad_l, pad_w, pad_r = float(iac["pad_length_x_mm"]), float(iac["pad_width_y_mm"]), float(iac["pad_corner_radius_mm"])
    fl_nx, fl_px, base_wy = float(iac.get("skirt_flare_neg_x_mm", 14.0)), float(iac.get("skirt_flare_pos_x_mm", 4.0)), float(iac.get("base_width_y_mm", 80.0))
    r_edge = min(float(iac.get("top_chamfer_mm", 2.2)), 2.2)

    z_skirt_bot = float(iac.get("base_z_mm", 28.0))
    z_collar, n_p = 47.0, 128
    iac_rings = []
    for k in range(26):
        u = k / 25.0
        cove = (1.0 - u) ** 2.2
        x_min_k, x_max_k = (xc - 0.5 * pad_l) - fl_nx * cove, (xc + 0.5 * pad_l) + fl_px * cove
        uv = rounded_rect_points(x_max_k - x_min_k, pad_w + (base_wy - pad_w) * cove, pad_r + 8.0 * cove, n_p)
        iac_rings.append(np.column_stack([uv[:, 0] + 0.5 * (x_min_k + x_max_k), uv[:, 1] + yc, np.full(n_p, z_skirt_bot + (z_collar - z_skirt_bot) * u)]))
    for zk in (50.0, top_z - r_edge - 4.0):
        uv = rounded_rect_points(pad_l, pad_w, pad_r, n_p)
        iac_rings.append(np.column_stack([uv[:, 0] + xc, uv[:, 1] + yc, np.full(n_p, zk)]))
    for th in np.linspace(0.0, 0.5 * math.pi, 9):
        inset = r_edge * (1.0 - math.cos(th))
        uv_k = rounded_rect_points(pad_l - 2.0 * inset, pad_w - 2.0 * inset, max(pad_r - inset, 2.0), n_p)
        iac_rings.append(np.column_stack([uv_k[:, 0] + xc, uv_k[:, 1] + yc, np.full(n_p, (top_z - r_edge) + r_edge * math.sin(th))]))

    pad_outer = trimesh_to_manifold(loft_closed_solid(iac_rings))

    cutters: list[md.Manifold] = []
    b_rad, b_half, b_bot = iac["bolt_pilot_diameter_mm"] * 0.5, iac["bolt_spacing_y_mm"] * 0.5, top_z - iac["bolt_depth_mm"]
    for sy in (-1.0, 1.0):
        cutters.append(make_cylinder_along(np.array([xc, yc + sy * b_half, b_bot]), np.array([xc, yc + sy * b_half, top_z + 4.0]), b_rad, segments=64))

    p_rad = iac["port_diameter_mm"] * 0.5
    # Downstream plenum discharge port: single continuous loft with oblique bellmouth flare (exits cleanly below Z=40.77 mm roof)
    ang_p = np.linspace(0.0, 2.0 * math.pi, 64, endpoint=False)
    cos_p, sin_p = np.cos(ang_p), np.sin(ang_p)
    disch_rings = [
        np.column_stack([x_plenum_port + p_rad * cos_p, yc + p_rad * sin_p, np.full(64, top_z + 4.0)]),
        np.column_stack([x_plenum_port + p_rad * cos_p, yc + p_rad * sin_p, np.full(64, 45.0)]),
    ]
    th_max = 0.38 * math.pi
    denom = 1.0 - math.cos(th_max)
    for th in np.linspace(0.0, th_max, 13)[1:]:
        rk = p_rad + 2.3 * (1.0 - math.cos(th)) / denom
        zk = 45.0 - 7.0 * (math.sin(th) / math.sin(th_max))
        disch_rings.append(np.column_stack([x_plenum_port + rk * cos_p, yc + rk * sin_p, np.full(64, zk)]))
    disch_rings.append(np.column_stack([x_plenum_port + 8.8 * cos_p, yc + 8.8 * sin_p, np.full(64, 32.0)]))
    cutters.append(trimesh_to_manifold(loft_closed_solid(disch_rings[::-1])))

    # Upstream supply pocket with rounded bowl bottom tangent to Ø12.4 mm feed duct
    z_elbow = float(iac.get("supply_elbow_z_mm", 54.6))
    supply_upper = make_cylinder_along(np.array([x_supply_port, yc, z_elbow]), np.array([x_supply_port, yc, top_z + 4.0]), p_rad, segments=64)
    bowl_rings = [
        np.column_stack([
            x_supply_port + max(0.2, p_rad * math.cos(th)) * np.cos(np.linspace(0.0, 2.0 * math.pi, 64, endpoint=False)),
            yc + max(0.2, p_rad * math.cos(th)) * np.sin(np.linspace(0.0, 2.0 * math.pi, 64, endpoint=False)),
            np.full(64, z_elbow - 6.2 * math.sin(th)),
        ])
        for th in np.linspace(0.0, 0.5 * math.pi, 13)
    ]
    supply_cyl = supply_upper + trimesh_to_manifold(loft_closed_solid(bowl_rings[::-1]))
    cutters.append(supply_cyl)

    tap_face = iac.get("side_supply_tap_face", "pos_y")
    if iac.get("side_supply_tap_enabled", True):
        tap_rad, tap_z = iac["side_supply_tap_diameter_mm"] * 0.5, float(iac["side_supply_tap_z_mm"])
        if tap_face == "pos_y":
            cutters.append(make_cylinder_along(np.array([x_supply_port, yc - 2.0, tap_z]), np.array([x_supply_port, yc + 0.5 * pad_w + 4.0, tap_z]), tap_rad, segments=64))
        elif tap_face == "neg_y":
            cutters.append(make_cylinder_along(np.array([x_supply_port, yc - 0.5 * pad_w - 4.0, tap_z]), np.array([x_supply_port, yc + 2.0, tap_z]), tap_rad, segments=64))
        else:
            cutters.append(make_cylinder_along(np.array([x_supply_port - 2.0, yc, tap_z]), np.array([xc + 0.5 * pad_l + 4.0, yc, tap_z]), tap_rad, segments=64))
    else:
        tap_face = None

    return {"outer": pad_outer, "cutters": m_union(cutters), "supply": supply_cyl, "tap_face": tap_face}


def build_cable_bracket_boss_components(params: dict, neck_outer: md.Manifold) -> dict | None:
    """Build two separate Ø15 mm bracket posts on the throttle neck, with eased radiused feet."""
    cfg = params["throttle_body"].get("cable_bracket_boss")
    if not cfg or not cfg.get("enabled", False):
        return None

    start, c0, c1, end, _, _, _ = tb_neck_bezier_points(params)
    center, tangent = bezier_point_and_tangent(start, c0, c1, end, float(cfg["neck_t_center"]))
    lateral = np.array([tangent[1], -tangent[0]])
    lateral /= np.linalg.norm(lateral)
    off_xy = np.asarray(cfg.get("offset_xy_mm", [0.0, 0.0]), dtype=np.float64)
    center_xy = center[:2] + lateral * float(cfg.get("lateral_front_offset_mm", 0.0)) + off_xy
    half_pitch = float(cfg["bolt_spacing_mm"]) / 2.0
    top = float(cfg["top_z_mm"])
    hole_centers = [np.r_[center_xy + side * half_pitch * lateral, top - float(cfg["bolt_depth_mm"])] for side in (-1.0, 1.0)]
    cutters = [
        make_cylinder_along(pt, np.array([pt[0], pt[1], top + 4.0]), float(cfg["bolt_pilot_diameter_mm"]) / 2.0, segments=48)
        for pt in hole_centers
    ]

    shaft = float(cfg.get("post_diameter_mm", 15.0)) / 2.0
    foot = float(cfg.get("foot_diameter_mm", 19.5)) / 2.0
    edge = 0.8
    posts = []
    for x, y, _ in hole_centers:
        hits = neck_outer.ray_cast([x, y, top + 20.0], [x, y, -100.0])
        if not hits:
            raise ValueError(f"No throttle-neck wall under cable post at {x:.2f}, {y:.2f}")
        roof = hits[0].position[2]
        lower = roof - 4.0
        shoulder = min(roof + 8.0, top - edge - 0.5)
        stations = [
            (z, shaft + (foot - shaft) * (1.0 - eased_progress(float(t), 0.27, 0.38)))
            for z, t in zip(np.linspace(lower, shoulder, 18), np.linspace(0.0, 1.0, 18))
        ]
        stations.extend(
            (top - edge + edge * math.sin(angle), shaft - edge * (1.0 - math.cos(angle)))
            for angle in np.linspace(0.0, math.pi / 2.0, 8)
        )
        rings = [np.column_stack((ellipse_points(2.0 * r, 2.0 * r, 64) + [x, y], np.full(64, z))) for z, r in stations]
        posts.append(trimesh_to_manifold(loft_closed_solid(rings)))
    return {"outer": m_union(posts), "posts": posts, "cutters": m_union(cutters), "hole_bottoms": hole_centers, "top_z": top}


def build_sculpted_runner_tie_web(x_left: float, x_right: float, params: dict) -> md.Manifold:
    """Build straight runner tie-bar with 360-deg conformal SDF rolling-ball fillets onto curved barrels."""
    r_cfg = params["runners"]
    tw, sp, sw, bm = r_cfg["tie_webs"], r_cfg["spigot"], r_cfg["sweep"], r_cfg["bellmouth"]
    wall, tip_y, sp_z = float(sp["wall_thickness_mm"]), float(sp["tip_y_mm"]), float(sp["center_z_mm"])
    sp_w_out, sp_h_out = float(sp["outer_width_mm"]), float(sp["outer_height_mm"])
    sweep_end_y = tip_y + float(sp["land_length_mm"])
    wall_flush = bool(bm.get("wall_flush_bellmouth", False))
    entry_wall = max(wall, 7.5)
    up_hint = np.array([0.0, 0.0, 1.0])

    def sample_runner_sdf_data(xc: float):
        sw_c = _runner_sweep_cfg(xc, params)
        entry_d = float(sw_c["plenum_entry_diameter_mm"])
        entry_w_in = (entry_d + 0.4) if wall_flush else entry_d
        entry_h_in = (entry_d - 4.2) if wall_flush else (entry_d - 6.0)
        entry_w_out, entry_h_out = entry_w_in + 2.0 * entry_wall, entry_h_in + 2.0 * entry_wall
        _, _, p0, p1, p2, p3 = runner_bezier_points(xc, params)
        centers_l, tans_l, u_l, v_l, a_l, b_l = [], [], [], [], [], []

        def _push(pt, tan, w_o, h_o):
            t_hat = tan / np.linalg.norm(tan)
            u_ax = np.cross(up_hint, t_hat)
            u_ax /= np.linalg.norm(u_ax)
            v_ax = np.cross(t_hat, u_ax)
            v_ax /= np.linalg.norm(v_ax)
            centers_l.append(pt)
            tans_l.append(t_hat)
            u_l.append(u_ax)
            v_l.append(v_ax)
            a_l.append(0.5 * w_o)
            b_l.append(0.5 * h_o)

        for k in range(121):
            t = k / 120.0
            pt, tan = bezier_point_and_tangent(p0, p1, p2, p3, t)
            s_t = 0.5 - 0.5 * math.cos(math.pi * t)
            _push(pt, tan, entry_w_out + (sp_w_out - entry_w_out) * s_t, entry_h_out + (sp_h_out - entry_h_out) * s_t)
        tan_sp = np.array([0.0, -1.0, 0.0])
        for y_s in np.linspace(sweep_end_y, tip_y, 21)[1:]:
            _push(np.array([xc, float(y_s), sp_z]), tan_sp, sp_w_out, sp_h_out)

        arr_c = np.asarray(centers_l, dtype=np.float64)
        order_y = np.argsort(arr_c[:, 1])
        data = {
            "centers": arr_c,
            "tangents": np.asarray(tans_l, dtype=np.float64),
            "u_axes": np.asarray(u_l, dtype=np.float64),
            "v_axes": np.asarray(v_l, dtype=np.float64),
            "a_out": np.asarray(a_l, dtype=np.float64),
            "b_out": np.asarray(b_l, dtype=np.float64),
        }
        return data, arr_c[order_y, 1], arr_c[order_y, 2]

    left_data, yl, zl = sample_runner_sdf_data(x_left)
    right_data, yr, zr = sample_runner_sdf_data(x_right)

    def runner_outer_sdf(pt: np.ndarray, rdata: dict[str, np.ndarray]) -> float:
        centers, tans = rdata["centers"], rdata["tangents"]
        diffs = centers - pt[None, :]
        idx = int(np.argmin(np.einsum("ij,ij->i", diffs, diffs)))
        m_cnt = len(centers)
        ds = float(np.dot(pt - centers[idx], tans[idx]))
        if ds >= 0.0 and idx < m_cnt - 1:
            idx2 = idx + 1
            alpha = float(np.clip(ds / max(float(np.linalg.norm(centers[idx2] - centers[idx])), 1e-6), 0.0, 1.0))
        elif ds < 0.0 and idx > 0:
            idx2 = idx - 1
            alpha = float(np.clip(-ds / max(float(np.linalg.norm(centers[idx] - centers[idx2])), 1e-6), 0.0, 1.0))
        else:
            idx2, alpha = idx, 0.0
        c_loc = (1.0 - alpha) * centers[idx] + alpha * centers[idx2]
        u_loc = (1.0 - alpha) * rdata["u_axes"][idx] + alpha * rdata["u_axes"][idx2]
        v_loc = (1.0 - alpha) * rdata["v_axes"][idx] + alpha * rdata["v_axes"][idx2]
        u_loc /= np.linalg.norm(u_loc)
        v_loc /= np.linalg.norm(v_loc)
        a_loc = float((1.0 - alpha) * rdata["a_out"][idx] + alpha * rdata["a_out"][idx2])
        b_loc = float((1.0 - alpha) * rdata["b_out"][idx] + alpha * rdata["b_out"][idx2])
        rel = pt - c_loc
        du, dv = float(np.dot(rel, u_loc)), float(np.dot(rel, v_loc))
        q = math.hypot(du / a_loc, dv / b_loc)
        if q < 1e-8:
            return -min(a_loc, b_loc)
        return q * (q - 1.0) / math.hypot(du / (a_loc * a_loc), dv / (b_loc * b_loc))

    def nearest_runner_sdf_and_normal(pt: np.ndarray) -> tuple[float, np.ndarray]:
        d0 = min(runner_outer_sdf(pt, left_data), runner_outer_sdf(pt, right_data))
        eps = 0.15
        gx = (min(runner_outer_sdf(pt + np.array([eps, 0.0, 0.0]), left_data), runner_outer_sdf(pt + np.array([eps, 0.0, 0.0]), right_data)) - d0) / eps
        gy = (min(runner_outer_sdf(pt + np.array([0.0, eps, 0.0]), left_data), runner_outer_sdf(pt + np.array([0.0, eps, 0.0]), right_data)) - d0) / eps
        gz = (min(runner_outer_sdf(pt + np.array([0.0, 0.0, eps]), left_data), runner_outer_sdf(pt + np.array([0.0, 0.0, eps]), right_data)) - d0) / eps
        g = np.array([gx, gy, gz], dtype=np.float64)
        nl = float(np.linalg.norm(g))
        return (d0, g / nl) if nl >= 1e-8 else (d0, np.array([1.0, 0.0, 0.0]))

    y0, y1 = float(tw.get("waist_y_start_mm", -108.0)), float(tw.get("waist_y_end_mm", -78.0))
    hz = 0.5 * float(tw.get("waist_height_mm", 18.0))
    r_end = min(float(tw.get("edge_radius_mm", 5.5)), hz * 0.92, 0.36 * (y1 - y0))
    r_fil = float(tw.get("root_fillet_span_mm", 9.0))
    y_inner0, y_inner1 = y0 + r_end, y1 - r_end
    n_edge, n_arc = 28, 28
    rings = []

    for x in np.linspace(x_left + 16.0, x_right - 16.0, 120):
        frac_lr = (x - x_left) / (x_right - x_left)
        z_c = lambda yv: (1.0 - frac_lr) * np.interp(yv, yl, zl) + frac_lr * np.interp(yv, yr, zr)
        pts_yz, nrms_yz = [], []

        ys_bot = np.linspace(y_inner0, y_inner1, n_edge, endpoint=False)
        zs_bot = z_c(ys_bot) - hz
        for yy, zz, sl in zip(ys_bot, zs_bot, np.gradient(zs_bot, ys_bot)):
            nm = math.hypot(float(sl), 1.0)
            pts_yz.append([float(yy), float(zz)])
            nrms_yz.append([float(sl) / nm, -1.0 / nm])

        z_rc = float(z_c(y_inner1))
        for ang in np.linspace(-0.5 * math.pi, 0.5 * math.pi, n_arc, endpoint=False):
            nm = math.hypot(math.cos(ang) / r_end, math.sin(ang) / hz)
            pts_yz.append([y_inner1 + r_end * math.cos(ang), z_rc + hz * math.sin(ang)])
            nrms_yz.append([(math.cos(ang) / r_end) / nm, (math.sin(ang) / hz) / nm])

        ys_top = np.linspace(y_inner1, y_inner0, n_edge, endpoint=False)
        zs_top = z_c(ys_top) + hz
        for yy, zz, sl in zip(ys_top, zs_top, np.gradient(zs_top, ys_top)):
            nm = math.hypot(float(sl), 1.0)
            pts_yz.append([float(yy), float(zz)])
            nrms_yz.append([-float(sl) / nm, 1.0 / nm])

        z_fc = float(z_c(y_inner0))
        for ang in np.linspace(0.5 * math.pi, 1.5 * math.pi, n_arc, endpoint=False):
            nm = math.hypot(math.cos(ang) / r_end, math.sin(ang) / hz)
            pts_yz.append([y_inner0 + r_end * math.cos(ang), z_fc + hz * math.sin(ang)])
            nrms_yz.append([(math.cos(ang) / r_end) / nm, (math.sin(ang) / hz) / nm])

        ring = np.column_stack([np.full(len(pts_yz), float(x)), np.asarray(pts_yz, dtype=np.float64)])
        for idx in range(len(ring)):
            p_base = ring[idx]
            d_run, n_run = nearest_runner_sdf_and_normal(p_base)
            if d_run >= r_fil:
                continue
            n_bar = np.array([0.0, nrms_yz[idx][0], nrms_yz[idx][1]], dtype=np.float64)
            t_surf = n_bar - float(np.dot(n_bar, n_run)) * n_run
            ts_len = float(np.linalg.norm(t_surf))
            t_surf = (t_surf / ts_len) if ts_len > 1e-6 else n_bar
            u = float(np.clip(1.0 - max(d_run, 0.0) / r_fil, 0.0, 1.0))
            fade_in = float(np.clip((d_run + 6.5) / 6.5, 0.0, 1.0))
            fade_in = fade_in * fade_in * (3.0 - 2.0 * fade_in)
            delta_t = fade_in * r_fil * (1.0 - math.sqrt(max(0.0, 1.0 - (0.88 * u) ** 2)))
            p_tang = p_base + delta_t * t_surf
            d_tang, n_tang = nearest_runner_sdf_and_normal(p_tang)
            ring[idx] = p_tang + ((d_run - fade_in * 0.3 * (u**0.5)) - d_tang) * n_tang
        rings.append(ring)

    return trimesh_to_manifold(loft_closed_solid(rings))


def build_fitment_gauges(params: dict) -> dict[str, md.Manifold]:
    """Build quick-print runner boot gauge, TB flange gauge, IACV gauge, and alignment dowels."""
    sp, g = params["runners"]["spigot"], params["gauges"]
    n_pts, wall = params["runners"]["sweep"]["profile_segments"], sp["wall_thickness_mm"]
    w_out, h_out, r_out = sp["outer_width_mm"], sp["outer_height_mm"], sp["corner_radius_mm"]
    w_in, h_in, r_in = w_out - 2.0 * wall, h_out - 2.0 * wall, r_out - wall

    bead_h, bead_w, total_len = sp["retention_bead_height_mm"], sp["retention_bead_width_mm"], g["boot_fit_gauge_length_mm"]
    z_tip = total_len
    z_b_start = z_tip - sp["retention_bead_offset_from_tip_mm"]
    z_b_end = z_b_start - bead_w
    stations = [(0.0, 3.0), (5.0, 3.0), (6.5, 0.0), (z_b_end, 0.0)]
    for b_idx in range(1, 20):
        frac = b_idx / 20.0
        stations.append((z_b_end + frac * bead_w, bead_h * math.sin(math.pi * frac)))
    stations.extend([(z_b_start, 0.0), (z_tip - 0.8, 0.0), (z_tip, -0.8)])
    rings = [np.column_stack([uv[:, 0], uv[:, 1], np.full(n_pts, z)]) for z, dr in stations for uv in [rounded_rect_points(w_out + 2.0 * dr, h_out + 2.0 * dr, r_out + dr, n_pts)]]
    boot_gauge = trimesh_to_manifold(loft_closed_solid(rings)) - make_rounded_prism(w_in, h_in, r_in, total_len + 4.0, segments=n_pts, center=(0.0, 0.0, total_len * 0.5), axis="z")

    tb, t_g = params["throttle_body"], g["tb_fit_gauge_thickness_mm"]
    tb_plate = make_rounded_prism(tb["flange_width_mm"], tb["flange_height_mm"], tb["flange_corner_radius_mm"], t_g, segments=128, center=(0.0, 0.0, t_g * 0.5), axis="z")
    bx, by, b_rad = tb["bolt_spacing_x_mm"] * 0.5, tb["bolt_spacing_y_mm"] * 0.5, tb["bolt_hole_diameter_mm"] * 0.5
    bore_u, bore_v = tb.get("bore_from_bolt_grid_uv_mm", [0.0, 0.0])
    tb_cutters = [md.Manifold.cylinder(t_g + 4.0, tb["bore_diameter_mm"] * 0.5, tb["bore_diameter_mm"] * 0.5, circular_segments=128, center=True).translate([bore_u, bore_v, t_g * 0.5])]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tb_cutters.append(md.Manifold.cylinder(t_g + 4.0, b_rad, b_rad, circular_segments=64, center=True).translate([sx * bx, sy * by, t_g * 0.5]))
    tb_gauge = m_diff(tb_plate, tb_cutters)

    iac, t_iac = params["throttle_body"]["iacv_mount"], g["iacv_fit_gauge_thickness_mm"]
    iac_plate = make_rounded_prism(iac["pad_length_x_mm"], iac["pad_width_y_mm"], iac["pad_corner_radius_mm"], t_iac, segments=128, center=(0.0, 0.0, t_iac * 0.5), axis="z")
    iac_cutters = [
        md.Manifold.cylinder(t_iac + 4.0, iac["port_diameter_mm"] * 0.5, iac["port_diameter_mm"] * 0.5, circular_segments=64, center=True).translate([sx * iac["port_spacing_x_mm"] * 0.5, 0.0, t_iac * 0.5])
        for sx in (-1.0, 1.0)
    ] + [
        md.Manifold.cylinder(t_iac + 4.0, 3.2, 3.2, circular_segments=64, center=True).translate([0.0, sy * iac["bolt_spacing_y_mm"] * 0.5, t_iac * 0.5])
        for sy in (-1.0, 1.0)
    ]
    iacv_gauge = m_diff(iac_plate, iac_cutters)

    pin_len, pin_diams = float(g.get("dowel_pin_length_mm", 20.0)), g.get("dowel_pin_diameters_mm", [5.85, 5.75])
    pin_solids = []
    for d_pin, y_off in zip([float(pin_diams[0]), float(pin_diams[0]), float(pin_diams[-1]), float(pin_diams[-1])], [-18.0, -6.0, 6.0, 18.0]):
        rp = d_pin * 0.5
        rc = max(rp - 0.85, 0.5)
        p_rings = [np.column_stack([uv[:, 0], uv[:, 1], np.full(48, zl)]) for zl, rad in [(0.0, rc), (0.9, rp), (pin_len - 0.9, rp), (pin_len, rc)] for uv in [rounded_rect_points(2.0 * rad, 2.0 * rad, rad, 48)]]
        pin_solids.append(trimesh_to_manifold(loft_closed_solid(p_rings)).rotate([0.0, 90.0, 0.0]).translate([-pin_len * 0.5, y_off, rp - 0.35]))
    dowel_pins = m_union([*pin_solids, md.Manifold.cube([1.8, 38.0, 0.85], center=True).translate([0.0, 0.0, 0.425])]) ^ md.Manifold.cube([200.0, 200.0, 200.0], center=True).translate([0.0, 0.0, 100.0])

    return {"boot_fit_gauge": boot_gauge, "tb_flange_fit_gauge": tb_gauge, "iacv_flange_fit_gauge": iacv_gauge, "alignment_dowel_pins": dowel_pins}


# ---------------------------------------------------------------------------
# Full Assembly Pipeline
# ---------------------------------------------------------------------------

def make_iacv_flange_feed_route(params: dict, tb_parts: dict) -> dict | None:
    """Build sealed internal IACV feed passage from flat TB face opening to IACV supply pocket."""
    tb_cfg = params["throttle_body"]
    cfg = tb_cfg.get("iacv_flange_feed")
    if not cfg or not cfg.get("route_path_xyz_mm"):
        return None

    port = ShapelyPolygon(cfg["face_opening_uv_mm"])
    radius = float(cfg["duct_diameter_mm"]) / 2.0
    wall = float(cfg["duct_wall_mm"])
    face, axis = tb_parts["flange_face_center"], tb_parts["tb_axis"]
    u, v, offset = throttle_mounting_frame(axis, tb_cfg)
    origin = face + offset
    axes = np.stack((u, v))
    cup = np.asarray(cfg["round_transition_center_uv_mm"], dtype=np.float64)
    depths = np.r_[-1.5, np.linspace(0.3, 11.0, 32), 11.65]

    def adapter(poly, end_radius: float) -> md.Manifold:
        outline = LineString(orient(poly, sign=1.0).exterior.coords)
        profile = np.asarray([outline.interpolate(i / 96, normalized=True).coords[0] for i in range(96)])
        start = profile[0] - np.mean(profile, axis=0)
        ang = math.atan2(float(start[1]), float(start[0]))
        rot = np.array([[math.cos(ang), math.sin(ang)], [-math.sin(ang), math.cos(ang)]])
        circle = cup + end_radius * ellipse_points(2.0, 2.0, 96) @ rot
        rings = []
        for d in depths:
            w = eased_progress((float(d) - 0.32) / 10.68, 0.26, 0.31)
            rings.append(origin - float(d) * axis + ((1.0 - w) * profile + w * circle) @ axes)
        return trimesh_to_manifold(loft_closed_solid(rings))

    inlet = adapter(port, radius)
    inlet_outer = adapter(port.buffer(wall), radius + wall).trim_by_plane(-axis, float((-axis) @ face) + 1.25)

    deltas = cfg.get("round_transition_approach_uv_mm", [])
    approach_depths = (11.0, 17.0, 24.0)[: 1 + len(deltas)]
    approach = [
        origin + (cup + np.asarray(delta, dtype=np.float64)) @ axes - depth * axis
        for depth, delta in zip(approach_depths, ([0.0, 0.0], *deltas), strict=True)
    ]
    iac = tb_cfg["iacv_mount"]
    x_sup = float(iac["x_center_mm"]) + float(iac["port_spacing_x_mm"]) / 2.0
    y_sup = float(iac["y_center_mm"])
    z_elbow = float(iac.get("supply_elbow_z_mm", 54.6))
    points = np.array([*approach, *cfg["route_path_xyz_mm"], [x_sup, y_sup, z_elbow]], dtype=np.float64)
    stations = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    curve = CubicSpline(stations, points, bc_type=((1, -axis), (1, [0.0, 1.0, 0.0])))
    ts = np.r_[-0.75, np.linspace(0.0, float(stations[-1]), 100)]
    positions, tangents = curve(ts), curve(ts, 1)

    def tube(rad: float, add_fairing: bool = False) -> md.Manifold:
        profile = ellipse_points(2.0 * rad, 2.0 * rad, 96)
        rings = []
        for idx, (pos, tan) in enumerate(zip(positions, tangents, strict=True)):
            ring = ring_frame_points(pos, tan, np.array([0.0, 0.0, 1.0]), profile)
            if add_fairing:
                t_hat = tan / np.linalg.norm(tan)
                down = np.array([-1.0, 0.0, 0.0]) + t_hat * t_hat[0]
                mag = float(np.linalg.norm(down))
                radial = (ring - pos) / rad
                s_norm = float(ts[idx]) / max(float(stations[-1]), 1e-6)
                fade_in = eased_progress((s_norm - 0.08) / 0.22, 0.35, 0.35)
                fade_out = 1.0 - eased_progress((s_norm - 0.72) / 0.22, 0.35, 0.35)
                span_w = fade_in * fade_out
                if mag > 1e-6:
                    cosine = np.clip(radial @ (down / mag), -1.0, 1.0)
                    sine = np.sqrt(np.maximum(1e-8, 1.0 - cosine**2) + 0.0049)
                    u_sh = np.clip((cosine - 0.50) / 0.35, 0.0, 1.0)
                    w_sh = u_sh * u_sh * (3.0 - 2.0 * u_sh)
                    shoulder = 1.0 + w_sh * np.maximum(0.0, math.sqrt(2.0) / (np.maximum(cosine, 0.0) + sine) - 1.0)
                    ring = pos + rad * radial * (1.0 + (shoulder - 1.0) * mag * span_w)[:, None]
            rings.append(ring)
        return trimesh_to_manifold(loft_closed_solid(rings))

    *_, p_fb, _, _ = tb_neck_bezier_points(params)
    bx, by, b_rad = tb_cfg["bolt_spacing_x_mm"] * 0.5, tb_cfg["bolt_spacing_y_mm"] * 0.5, tb_cfg["bolt_hole_diameter_mm"] * 0.5
    centers = [p_fb + offset + sx * bx * u + sy * by * v for sx in (-1.0, 1.0) for sy in (-1.0, 1.0)]
    sockets = m_union([make_cylinder_along(pt - 14.0 * axis, pt - 0.30 * axis, 6.27, 64) for pt in centers])
    holes = m_union([make_cylinder_along(pt - 2.0 * axis, pt + 15.0 * axis, b_rad, 64) for pt in centers])
    deck_guard = make_rounded_prism(
        float(iac["pad_length_x_mm"]), float(iac["pad_width_y_mm"]), float(iac["pad_corner_radius_mm"]), 35.0,
        segments=96, center=(float(iac["x_center_mm"]), y_sup, float(iac["top_z_mm"]) + 17.5), axis="z",
    )
    # Cast-in underside fairing web (-Z support skirt) filling any floating air gap beneath the IACV tube
    web_rings = []
    r_out = radius + wall
    for idx, (pos, tan) in enumerate(zip(positions, tangents, strict=True)):
        s_norm = float(ts[idx]) / max(float(stations[-1]), 1e-6)
        if s_norm < 0.02:
            continue
        t_hat = tan / np.linalg.norm(tan)
        lat = np.cross(np.array([0.0, 0.0, 1.0]), t_hat)
        lat_n = float(np.linalg.norm(lat))
        lat = (lat / lat_n) if lat_n > 1e-6 else np.array([1.0, 0.0, 0.0])
        hw = r_out * 0.72
        z_top_w = float(pos[2])
        z_bot_w = min(22.0, z_top_w - 4.0)
        web_rings.append(np.array([
            pos - lat * hw,
            pos + lat * hw,
            np.array([pos[0] + lat[0] * (hw * 1.15), pos[1] + lat[1] * (hw * 1.15), z_bot_w]),
            np.array([pos[0] - lat[0] * (hw * 1.15), pos[1] - lat[1] * (hw * 1.15), z_bot_w]),
        ], dtype=np.float64))
    fairing_web = trimesh_to_manifold(loft_closed_solid(web_rings)) - tb_parts["tb_bore"]
    fairing = bool(cfg.get("printer_fairing", False))
    ts_fine = np.linspace(0.0, float(stations[-1]), 400)
    d1, d2 = curve(ts_fine, 1), curve(ts_fine, 2)
    kappa = np.linalg.norm(np.cross(d1, d2), axis=1) / np.maximum(np.linalg.norm(d1, axis=1) ** 3, 1e-12)
    min_bend_r = float(1.0 / max(float(np.max(kappa)), 1e-9))

    return {
        "inner": inlet + tube(radius),
        "outer": (inlet_outer + tube(radius + wall, fairing) + fairing_web) - sockets - deck_guard,
        "centerline_length_mm": float(stations[-1]) + 11.0,
        "min_bend_radius_mm": min_bend_r,
        "sockets": sockets,
        "bolt_holes": holes,
        "iacv_deck_guard": deck_guard,
    }


def assemble_all(params: dict):
    pl_outer = build_plenum_loft(params, is_inner=False)
    pl_inner = build_plenum_loft(params, is_inner=True)

    runner_outers, runner_bores = [], []
    for x_c in params["runners"]["center_x_mm"]:
        rc = build_single_runner_components(x_c, params)
        runner_outers.append(rc["outer"])
        runner_bores.append(rc["inner_bore"])

    cxs = params["runners"]["center_x_mm"]
    webs = []
    if params["runners"]["tie_webs"]["enabled"]:
        webs.append(build_sculpted_runner_tie_web(float(cxs[0]), float(cxs[1]), params))
        webs.append(build_sculpted_runner_tie_web(float(cxs[2]), float(cxs[3]), params))

    boss_solids, boss_bores = [], []
    for key in ("vacuum_boss_pad", "vacuum_only_boss_pad"):
        pad_cfg = params["plenum"].get(key)
        if pad_cfg and pad_cfg.get("enabled"):
            pad_s, pad_b = build_boss_pad_components(pad_cfg, params)
            boss_solids.append(pad_s)
            boss_bores.extend(pad_b)

    tb_parts = build_throttle_body_components(params)
    iacv_parts = build_iacv_components(params) if params["throttle_body"]["iacv_mount"]["enabled"] else None
    cable_parts = build_cable_bracket_boss_components(params, tb_parts["outer"])
    iacv_route = make_iacv_flange_feed_route(params, tb_parts)
    if iacv_route is not None:
        tb_eff_outer = tb_parts["outer"] + iacv_route["outer"]
        tb_eff_cutters = tb_parts["cutters"] + iacv_route["inner"]
    else:
        tb_eff_outer = tb_parts["outer"]
        tb_eff_cutters = tb_parts["cutters"]

    # 1-piece full assembly
    outer_1pc = [pl_outer, *runner_outers, *webs, *boss_solids, tb_eff_outer]
    if iacv_parts is not None:
        outer_1pc.append(iacv_parts["outer"])
    if cable_parts is not None:
        outer_1pc.append(cable_parts["outer"])
    hollow_1pc = m_union(outer_1pc) - m_union([pl_inner, tb_eff_cutters])
    sub_1pc = [*runner_bores, *boss_bores]
    if iacv_parts is not None:
        sub_1pc.append(iacv_parts["cutters"])
    if cable_parts is not None:
        sub_1pc.append(cable_parts["cutters"])
    final_1pc = m_diff(hollow_1pc, sub_1pc)

    # 2-piece split assembly (with center split flange at X=0)
    split_parts = build_center_split_flange_and_cutters(params)
    if params["center_split"].get("keep_plenum_cavity_clear", False):
        split_parts["flange_ring"] = split_parts["flange_ring"] - pl_inner
    outer_split = m_union([pl_outer, *runner_outers, *webs, *boss_solids, tb_eff_outer, *([iacv_parts["outer"]] if iacv_parts else []), *([cable_parts["outer"]] if cable_parts else [])])
    hollow_split = outer_split - m_union([pl_inner, tb_eff_cutters])
    with_flange = m_union([hollow_split, split_parts["flange_ring"]])
    sub_split = [*runner_bores, *boss_bores, split_parts["hole_cutters"], *([iacv_parts["cutters"]] if iacv_parts else []), *([cable_parts["cutters"]] if cable_parts else [])]
    full_for_split = m_diff(with_flange, sub_split)

    x_split = params["center_split"]["split_x_mm"]
    big = 1000.0
    left_box = md.Manifold.cube([big, big, big], center=True).translate([x_split - big * 0.5, 0.0, 0.0])
    right_box = md.Manifold.cube([big, big, big], center=True).translate([x_split + big * 0.5, 0.0, 0.0])

    split_left = full_for_split ^ left_box
    if split_parts["oring_cutter"] is not None:
        split_left = split_left - split_parts["oring_cutter"]
    split_right = full_for_split ^ right_box

    def center_xy_on_bed(solid: md.Manifold) -> md.Manifold:
        bb = solid.bounding_box()
        return solid.translate([-0.5 * (bb[0] + bb[3]), -0.5 * (bb[1] + bb[4]), -bb[2]])

    split_left_print = center_xy_on_bed(split_left.rotate([0.0, 90.0, 0.0]))
    split_right_print = center_xy_on_bed(split_right.rotate([0.0, -90.0, 0.0]))
    gauges = build_fitment_gauges(params)

    return {
        "svt_intake_manifold_v2_1piece_full": final_1pc,
        "svt_intake_manifold_v2_split_left_cyl1_2": split_left,
        "svt_intake_manifold_v2_split_right_cyl3_4_tb": split_right,
        "svt_intake_manifold_v2_split_left_print_oriented": split_left_print,
        "svt_intake_manifold_v2_split_right_print_oriented": split_right_print,
        "svt_v2_runner_boot_fit_gauge": gauges["boot_fit_gauge"],
        "svt_v2_tb_flange_fit_gauge": gauges["tb_flange_fit_gauge"],
        "svt_v2_iacv_flange_fit_gauge": gauges["iacv_flange_fit_gauge"],
        "svt_v2_alignment_dowel_pins": gauges["alignment_dowel_pins"],
        "_plenum_inner_cavity": pl_inner,
        "_tb_bore_solid": tb_parts["tb_bore"],
        "_runner_outers": runner_outers,
        "_runner_bores": runner_bores,
        "_split_parts": split_parts,
        "_tb_parts": tb_parts,
        "_iacv_parts": iacv_parts,
        "_iacv_route": iacv_route,
        "_cable_parts": cable_parts,
    }


# ---------------------------------------------------------------------------
# Section & Ray Audit Helpers (Codex Check Geometry Equivalents)
# ---------------------------------------------------------------------------

def _section_2d(mesh: trimesh.Trimesh, origin: np.ndarray, axis: np.ndarray) -> np.ndarray:
    axis = np.asarray(axis, dtype=float)
    axis /= np.linalg.norm(axis)
    up = np.array([0.0, 0.0, 1.0]) if abs(axis[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(up, axis)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    lines = trimesh.intersections.mesh_plane(mesh, axis, origin)
    if len(lines) == 0:
        return np.zeros((0, 2, 2), dtype=float)
    return (lines - origin) @ np.column_stack((u, v))


def _ray_distances(lines: np.ndarray, direction: np.ndarray, origin=(0.0, 0.0)) -> np.ndarray:
    if len(lines) == 0:
        return np.zeros(0, dtype=float)
    a, b = (lines - np.asarray(origin)).transpose(1, 0, 2)
    e = b - a
    dx, dy = direction
    det = dx * e[:, 1] - dy * e[:, 0]
    valid = np.abs(det) > 1e-10
    a, e, det = a[valid], e[valid], det[valid]
    t = (a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / det
    frac = (a[:, 0] * dy - a[:, 1] * dx) / det
    hits = np.sort(t[(t > 0.0) & (fraction_ok := (frac >= -1e-9) & (frac <= 1.0 + 1e-9))])
    _ = fraction_ok
    return hits[np.r_[True, np.diff(hits) > 0.02]] if len(hits) else hits


def audit_runner_root_walls_72ray(mesh: trimesh.Trimesh, params: dict) -> list[dict]:
    angles = np.deg2rad(np.arange(72) * 5.0 + 0.37)
    rays = np.column_stack((np.cos(angles), np.sin(angles)))
    results = []
    for cyl_idx, xc in enumerate(params["runners"]["center_x_mm"], start=1):
        tip, axis, *controls = runner_bezier_points(xc, params)
        stations = [(f"{s:g} mm after lip", tip + s * axis, axis) for s in (6, 8, 10, 12, 14, 16, 18)]
        stations += [(f"Bezier t={t:g}", *bezier_point_and_tangent(*controls, t)) for t in (0.025, 0.05, 0.10, 0.15, 0.20)]

        min_press_wall = 999.0
        min_press_info = None
        min_all_span = 999.0
        min_all_info = None
        for label, pos, nrm in stations:
            lines = _section_2d(mesh, pos, nrm)
            for ang, ray in zip(angles, rays):
                d = _ray_distances(lines, ray)
                if len(d) >= 2 and 8.0 < d[0] < 34.0 and d[1] < 39.0:
                    w = float(d[1] - d[0])
                    if w < min_all_span:
                        min_all_span = w
                        min_all_info = {"station": label, "angle_deg": round(float(np.rad2deg(ang)), 2)}
                    if len(d) == 2 and w < min_press_wall:
                        min_press_wall = w
                        min_press_info = {"station": label, "angle_deg": round(float(np.rad2deg(ang)), 2)}
        results.append({
            "cylinder": cyl_idx,
            "x_mm": xc,
            "min_pressure_wall_mm": round(min_press_wall, 3),
            "min_pressure_loc": min_press_info,
            "min_all_ray_span_mm": round(min_all_span, 3),
            "min_all_ray_loc": min_all_info,
        })
    return results


def audit_iacv_floor_468ray(mesh: trimesh.Trimesh, params: dict) -> dict:
    cfg = params["throttle_body"]["iacv_mount"]
    x0 = float(cfg["x_center_mm"]) + float(cfg["port_spacing_x_mm"]) * 0.5
    y0 = float(cfg["y_center_mm"])
    z_pocket = float(cfg["supply_pocket_bottom_z_mm"])
    sampled = []
    for dx in np.arange(-5.75, 6.0, 0.5):
        x = x0 + dx
        keep = (mesh.triangles[:, :, 0].min(axis=1) <= x + 0.5) & (mesh.triangles[:, :, 0].max(axis=1) >= x - 0.5)
        loc = trimesh.Trimesh(vertices=mesh.vertices, faces=mesh.faces[keep], process=False)
        lines = _section_2d(loc, np.array([x, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]))
        for dy in np.arange(-5.75, 6.0, 0.5):
            if dx * dx + dy * dy >= 6.1**2:
                continue
            z_hits = _ray_distances(lines, (0.0, 1.0), origin=(y0 + dy, 0.0))
            assert len(z_hits) >= 2 and float(z_hits[1]) >= z_pocket - 0.02, f"IACV pocket floor miss at ({x},{y0+dy}): {z_hits}"
            sampled.append({"x_mm": round(float(x), 3), "y_mm": round(float(y0 + dy), 3), "wall_mm": float(z_hits[1] - z_hits[0])})
    c_lines = _section_2d(mesh, np.array([x0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]))
    c_hits = _ray_distances(c_lines, (0.0, 1.0), origin=(y0, 0.0))
    m_min = min(sampled, key=lambda s: s["wall_mm"])
    return {
        "samples": len(sampled),
        "centerline_wall_mm": round(float(c_hits[1] - c_hits[0]), 3),
        "min_wall_mm": round(float(m_min["wall_mm"]), 3),
        "min_location_mm": [m_min["x_mm"], m_min["y_mm"]],
    }


def audit_real_stl_3d_flood_fill(full_mesh: trimesh.Trimesh, params: dict, tb_parts: dict, iacv_route: dict | None) -> dict:
    """
    Real-STL 3D flood-fill audit on the exported 1-piece STL:
      - Caps all external ports (4 spigots, TB flange, IACV top, NPT boss pads)
      - Voxelizes at dx=2.0 mm and runs 6-connected 3D flood-fill
      - Asserts 0 air leaks, 100% isolated continuous IACV duct, 0 under-tube floating air voxels, 0 overhanging IACV pedestal columns.
    """
    from scipy.ndimage import label

    caps: list[md.Manifold] = []
    tip_y = float(params["runners"]["spigot"]["tip_y_mm"])
    sp_z = float(params["runners"]["spigot"]["center_z_mm"])
    for xc in params["runners"]["center_x_mm"]:
        caps.append(make_cylinder_along(np.array([xc, tip_y - 4.0, sp_z]), np.array([xc, tip_y + 2.0, sp_z]), 30.0, 48))

    face, axis = tb_parts["flange_face_center"], tb_parts["tb_axis"]
    _, _, offset = throttle_mounting_frame(axis, params["throttle_body"])
    caps.append(make_cylinder_along(face + offset - 0.5 * axis, face + offset + 6.0 * axis, 65.0, 64))

    iac = params["throttle_body"]["iacv_mount"]
    xc_i, yc_i, top_z_i = float(iac["x_center_mm"]), float(iac["y_center_mm"]), float(iac["top_z_mm"])
    caps.append(make_rounded_prism(float(iac["pad_length_x_mm"]) + 4.0, float(iac["pad_width_y_mm"]) + 4.0, 8.0, 6.0, segments=48, center=(xc_i, yc_i, top_z_i + 2.5), axis="z"))

    for key in ("vacuum_boss_pad", "vacuum_only_boss_pad"):
        pad = params["plenum"].get(key)
        if pad and pad.get("enabled"):
            caps.append(make_rounded_prism(float(pad["length_x_mm"]) + 4.0, float(pad["width_y_mm"]) + 4.0, 6.0, 6.0, segments=48, center=(float(pad["x_center_mm"]), float(pad["y_center_mm"]), 52.0), axis="z"))

    capped_solid = trimesh_to_manifold(full_mesh) + m_union(caps)
    capped_mesh = manifold_to_trimesh(capped_solid)

    dx = 2.0
    bmin = capped_mesh.bounds[0] - 6.0
    bmax = capped_mesh.bounds[1] + 6.0
    xs = np.arange(bmin[0], bmax[0] + dx, dx)
    ys = np.arange(bmin[1], bmax[1] + dx, dx)
    zs = np.arange(bmin[2], bmax[2] + dx, dx)

    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    origins = np.column_stack([gx.ravel(), gy.ravel(), np.full(gx.size, bmin[2] - 2.0)])
    dirs = np.tile(np.array([[0.0, 0.0, 1.0]]), (gx.size, 1))
    locs, ray_idx, _ = capped_mesh.ray.intersects_location(ray_origins=origins, ray_directions=dirs)

    solid = np.zeros((len(xs), len(ys), len(zs)), dtype=bool)
    order = np.argsort(ray_idx)
    ray_idx_s, z_hits_s = ray_idx[order], locs[order, 2]
    splits = np.flatnonzero(np.diff(ray_idx_s)) + 1
    groups_r = np.split(ray_idx_s, splits) if len(ray_idx_s) else []
    groups_z = np.split(z_hits_s, splits) if len(ray_idx_s) else []
    nx, ny, _ = solid.shape
    for r_arr, zh in zip(groups_r, groups_z):
        if len(zh) < 2:
            continue
        r = int(r_arr[0])
        ix, iy = r // ny, r % ny
        zh_sorted = np.sort(zh)
        for k in range(0, len(zh_sorted) - 1, 2):
            k0 = max(0, int(math.ceil((zh_sorted[k] - bmin[2]) / dx)))
            k1 = min(len(zs) - 1, int(math.floor((zh_sorted[k + 1] - bmin[2]) / dx)))
            if k1 >= k0:
                solid[ix, iy, k0 : k1 + 1] = True

    labels, n_comp = label(~solid)
    amb_lbl = int(labels[0, 0, 0])

    def pt_lbl(pt: np.ndarray) -> int:
        ix = int(np.clip(round((float(pt[0]) - bmin[0]) / dx), 0, len(xs) - 1))
        iy = int(np.clip(round((float(pt[1]) - bmin[1]) / dx), 0, len(ys) - 1))
        iz = int(np.clip(round((float(pt[2]) - bmin[2]) / dx), 0, len(zs) - 1))
        return int(labels[ix, iy, iz])

    main_lbl = pt_lbl(np.array([0.0, 0.0, 0.0]))
    assert main_lbl != 0 and main_lbl != amb_lbl, f"3D flood-fill air leak: main={main_lbl}, amb={amb_lbl}"

    x_sup = xc_i + float(iac["port_spacing_x_mm"]) * 0.5
    z_elb = float(iac.get("supply_elbow_z_mm", 54.6))
    iacv_lbl = pt_lbl(np.array([x_sup, yc_i, z_elb]))
    assert iacv_lbl != 0 and iacv_lbl != main_lbl and iacv_lbl != amb_lbl, f"IACV pocket not isolated: iacv={iacv_lbl}, main={main_lbl}, amb={amb_lbl}"

    under_tube_amb_voxels = 0
    overhang_pedestal_cols = 0
    if iacv_route is not None:
        tb_cfg = params["throttle_body"]
        u, v, offset = throttle_mounting_frame(axis, tb_cfg)
        cup = np.asarray(tb_cfg["iacv_flange_feed"]["round_transition_center_uv_mm"], dtype=np.float64)
        p_start = face + offset + cup[0] * u + cup[1] * v - 11.0 * axis
        p_mid = np.asarray(tb_cfg["iacv_flange_feed"]["route_path_xyz_mm"][0], dtype=np.float64)
        assert pt_lbl(p_start) == iacv_lbl and pt_lbl(p_mid) == iacv_lbl, f"IACV duct discontinuous: start={pt_lbl(p_start)}, mid={pt_lbl(p_mid)}, bowl={iacv_lbl}"

        r_out = float(tb_cfg["iacv_flange_feed"]["duct_diameter_mm"]) * 0.5 + float(tb_cfg["iacv_flange_feed"]["duct_wall_mm"])
        from scipy.interpolate import CubicSpline
        pts_sp = np.array([p_start, p_mid, [x_sup, yc_i, z_elb]], dtype=np.float64)
        st_sp = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts_sp, axis=0), axis=1))]
        sp_curve = CubicSpline(st_sp, pts_sp, bc_type=((1, -axis), (1, [0.0, 1.0, 0.0])))
        for s_frac in np.linspace(0.15, 0.85, 9):
            pm = sp_curve(float(s_frac * st_sp[-1]))
            ix = int(np.clip(round((float(pm[0]) - bmin[0]) / dx), 0, len(xs) - 1))
            iy = int(np.clip(round((float(pm[1]) - bmin[1]) / dx), 0, len(ys) - 1))
            z_lo = int(np.clip(round((28.0 - bmin[2]) / dx), 0, len(zs) - 1))
            z_hi = int(np.clip(round((float(pm[2]) - r_out - bmin[2]) / dx), 0, len(zs) - 1))
            if z_hi >= z_lo:
                under_tube_amb_voxels += int(np.sum(labels[ix, iy, z_lo : z_hi + 1] == amb_lbl))
        assert under_tube_amb_voxels == 0, f"Floating ambient-air gap under IACV tube: {under_tube_amb_voxels} voxels"

    half_l = float(iac["pad_length_x_mm"]) * 0.5
    half_w = float(iac["pad_width_y_mm"]) * 0.5
    z_lo_p = int(np.clip(round((28.0 - bmin[2]) / dx), 0, len(zs) - 1))
    z_hi_p = int(np.clip(round((top_z_i - 5.0 - bmin[2]) / dx), 0, len(zs) - 1))
    perim_pts = [
        (xc_i - (half_l - 4.5), yc_i - (half_w - 4.5)),
        (xc_i - (half_l - 4.5), yc_i + (half_w - 4.5)),
        (xc_i + (half_l - 4.5), yc_i - (half_w - 4.5)),
        (xc_i + (half_l - 4.5), yc_i + (half_w - 4.5)),
        (xc_i - (half_l - 1.5), yc_i),
        (xc_i + (half_l - 1.5), yc_i),
        (xc_i, yc_i - (half_w - 1.5)),
        (xc_i, yc_i + (half_w - 1.5)),
    ]
    for px, py in perim_pts:
        ix = int(np.clip(round((px - bmin[0]) / dx), 0, len(xs) - 1))
        iy = int(np.clip(round((py - bmin[1]) / dx), 0, len(ys) - 1))
        if int(np.sum(labels[ix, iy, z_lo_p : z_hi_p + 1] == amb_lbl)) > 0:
            overhang_pedestal_cols += 1
    assert overhang_pedestal_cols == 0, f"Overhanging IACV pedestal columns: {overhang_pedestal_cols}"

    return {
        "dx_mm": dx,
        "air_components": int(n_comp),
        "main_plenum_isolated": True,
        "iacv_duct_isolated_and_continuous": True,
        "under_tube_floating_air_voxels": under_tube_amb_voxels,
        "overhanging_iacv_pedestal_columns": overhang_pedestal_cols,
    }


def render_tb_iacv_slicer_closeups(full_mesh: trimesh.Trimesh, params: dict, tb_parts: dict, out_path: Path) -> None:
    """Render zero-decimation ray-traced close-ups of the exported STL from head-on (-tb_axis) and rear-top (+X/+Y/+Z)."""
    verts = full_mesh.vertices
    faces = full_mesh.faces
    keep = np.all(verts[faces][:, :, 0] >= 95.0, axis=1)
    sub_mesh = trimesh.Trimesh(vertices=verts, faces=faces[keep], process=False)

    axis = tb_parts["tb_axis"]
    view1_dir = -axis / np.linalg.norm(axis)
    view2_dir = np.array([-0.55, -0.62, -0.56], dtype=np.float64)
    view2_dir /= np.linalg.norm(view2_dir)

    bmin, bmax = sub_mesh.bounds
    ctr = 0.5 * (bmin + bmax)
    span = 0.62 * float(np.max(bmax - bmin))
    w_px, h_px = 320, 260

    def raytrace_view(vdir: np.ndarray, up_ref: np.ndarray) -> np.ndarray:
        right = np.cross(vdir, up_ref)
        right /= np.linalg.norm(right)
        up = np.cross(right, vdir)
        up /= np.linalg.norm(up)
        # Backface cull against view direction
        nrm_all = sub_mesh.face_normals
        front = (nrm_all @ vdir) < 0.0
        tris = sub_mesh.triangles[front]
        nrm = nrm_all[front]
        rel = tris - ctr[None, None, :]
        px = ((rel @ right) / span * 0.5 + 0.5) * (w_px - 1)
        py = (0.5 - (rel @ up) / (span * (h_px / w_px)) * 0.5) * (h_px - 1)
        pz = rel @ vdir  # smaller = closer to camera
        l1 = -vdir * 0.75 + up * 0.45 + right * 0.45
        l1 /= np.linalg.norm(l1)
        l2 = -vdir * 0.6 - up * 0.5 - right * 0.5
        l2 /= np.linalg.norm(l2)
        diff = 0.25 + 0.55 * np.abs(nrm @ l1) + 0.20 * np.abs(nrm @ l2)
        cols = np.clip(np.array([0.24, 0.29, 0.34])[None, :] * diff[:, None] * 1.45, 0.0, 1.0)
        zbuf = np.full((h_px, w_px), np.inf, dtype=np.float64)
        img = np.full((h_px, w_px, 3), [0.957, 0.953, 0.937], dtype=np.float64)
        x0, x1 = np.clip(np.floor(px.min(axis=1)).astype(int), 0, w_px - 1), np.clip(np.ceil(px.max(axis=1)).astype(int), 0, w_px - 1)
        y0, y1 = np.clip(np.floor(py.min(axis=1)).astype(int), 0, h_px - 1), np.clip(np.ceil(py.max(axis=1)).astype(int), 0, h_px - 1)
        for i in range(len(tris)):
            ax0, ax1, ay0, ay1 = int(x0[i]), int(x1[i]), int(y0[i]), int(y1[i])
            if ax1 < ax0 or ay1 < ay0:
                continue
            xs_b = np.arange(ax0, ax1 + 1, dtype=np.float64)
            ys_b = np.arange(ay0, ay1 + 1, dtype=np.float64)
            gx, gy = np.meshgrid(xs_b, ys_b)
            v0x, v1x, v2x = px[i, 0], px[i, 1], px[i, 2]
            v0y, v1y, v2y = py[i, 0], py[i, 1], py[i, 2]
            den = (v1y - v2y) * (v0x - v2x) + (v2x - v1x) * (v0y - v2y)
            if abs(den) < 1e-9:
                continue
            w0 = ((v1y - v2y) * (gx - v2x) + (v2x - v1x) * (gy - v2y)) / den
            w1 = ((v2y - v0y) * (gx - v2x) + (v0x - v2x) * (gy - v2y)) / den
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue
            z_val = w0 * pz[i, 0] + w1 * pz[i, 1] + w2 * pz[i, 2]
            sub_z = zbuf[ay0 : ay1 + 1, ax0 : ax1 + 1]
            upd = inside & (z_val < sub_z)
            if np.any(upd):
                sub_z[upd] = z_val[upd]
                img[ay0 : ay1 + 1, ax0 : ax1 + 1][upd] = cols[i]
        return img

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), dpi=150, facecolor="#f4f3ef")
    axes[0].imshow(raytrace_view(view1_dir, np.array([0.0, 0.0, 1.0])))
    axes[0].set_title("1. Head-On (-TB Axis): Bore & Kidney IACV Opening", fontsize=11, fontweight="bold")
    axes[0].axis("off")
    axes[1].imshow(raytrace_view(view2_dir, np.array([0.0, 0.0, 1.0])))
    axes[1].set_title("2. Rear-Top (+X/+Y/+Z): IACV Skirt, Tube & Fairing Web", fontsize=11, fontweight="bold")
    axes[1].axis("off")
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def audit_cable_boss_walls(solids: dict, params: dict) -> dict | None:
    cp = solids.get("_cable_parts")
    if not cp:
        return None
    tb_bore_mesh = manifold_to_trimesh(m_union([solids["_tb_bore_solid"], solids["_plenum_inner_cavity"]]))
    pts = np.asarray(cp["hole_bottoms"], dtype=np.float64)
    _, dists, _ = trimesh.proximity.closest_point(tb_bore_mesh, pts)
    return {"min_solid_wall_to_bore_mm": round(float(np.min(dists)), 3), "per_hole_wall_mm": [round(float(d), 3) for d in dists]}


# ---------------------------------------------------------------------------
# Visualization & Documentation Generators
# ---------------------------------------------------------------------------

def _add_section_patches(ax, polys_2d, facecolor: str, edgecolor: str, lw: float = 0.9, alpha: float = 1.0, ls: str = "-"):
    if not polys_2d:
        return
    sh_polys = [ShapelyPolygon(p) for p in polys_2d if len(p) >= 3]
    depths = [sum(1 for j, pj in enumerate(sh_polys) if i != j and pj.area > pi.area and pj.contains(pi.representative_point())) for i, pi in enumerate(sh_polys)]
    for i, pi in enumerate(sh_polys):
        if depths[i] % 2 != 0:
            continue
        rings = [np.asarray(pi.exterior.coords)] + [np.asarray(pj.exterior.coords) for j, pj in enumerate(sh_polys) if depths[j] == depths[i] + 1 and pi.contains(pj.representative_point())]
        verts, codes = [], []
        for r_idx, r in enumerate(rings):
            area = 0.5 * np.sum(r[:-1, 0] * r[1:, 1] - r[1:, 0] * r[:-1, 1])
            if (r_idx == 0 and area < 0) or (r_idx > 0 and area > 0):
                r = r[::-1]
            verts.extend(r)
            codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(r) - 2) + [MplPath.CLOSEPOLY])
        ax.add_patch(PathPatch(MplPath(np.asarray(verts), codes), facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, alpha=alpha, linestyle=ls))


def _plot_mesh_panel(ax, mesh: trimesh.Trimesh, title: str, elev: float, azim: float, color: str = "#3a434e", bounds_override=None, zoom_scale: float = 0.44, lightsource: LightSource | None = None, hide_axes: bool = False):
    ax.set_facecolor("#f5f4f0")
    kwargs = {"lightsource": lightsource} if lightsource is not None else {}
    ax.plot_trisurf(mesh.vertices[:, 0], mesh.vertices[:, 1], mesh.vertices[:, 2], triangles=mesh.faces, color=color, linewidth=0, antialiased=False, shade=True, **kwargs)
    mins, maxs = bounds_override if bounds_override is not None else (mesh.bounds[0], mesh.bounds[1])
    max_span = max(maxs - mins) * zoom_scale
    c = 0.5 * (mins + maxs)
    ax.set_xlim(c[0] - max_span, c[0] + max_span)
    ax.set_ylim(c[1] - max_span, c[1] + max_span)
    ax.set_zlim(c[2] - max_span, c[2] + max_span)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, fontsize=10.5, fontweight="bold", color="#1f242b", pad=6)
    if hide_axes:
        ax.set_axis_off()
    else:
        ax.set_xlabel("X (mm)", fontsize=8)
        ax.set_ylabel("Y (mm)", fontsize=8)
        ax.set_zlabel("Z (mm)", fontsize=8)
        ax.tick_params(labelsize=7)


def render_overview_png(meshes: dict, solids: dict, params: dict, out_path: Path):
    fig = plt.figure(figsize=(16, 11), facecolor="#f5f4f0")
    fig.suptitle("2004 Ford Focus SVT Turbo — Stage-2 V2 (Dropped Plenum + 32° Forward / +14° Upward TB + Cable Boss)", fontsize=14.5, fontweight="bold", y=0.97, color="#1f242b")

    ls = LightSource(azdeg=210, altdeg=48)
    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    _plot_mesh_panel(ax1, meshes["svt_intake_manifold_v2_1piece_full"], "Front-Top 3D View: Dropped Plenum, Rising Runners & Swept TB", 24, -62, "#46515c", zoom_scale=0.45, lightsource=ls)

    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    m_l, m_r = meshes["svt_intake_manifold_v2_split_left_cyl1_2"].copy(), meshes["svt_intake_manifold_v2_split_right_cyl3_4_tb"].copy()
    m_l.apply_translation([-22.0, 0.0, 0.0])
    m_r.apply_translation([22.0, 0.0, 0.0])
    _plot_mesh_panel(ax2, trimesh.util.concatenate([m_l, m_r]), "2-Piece Split Assembly (Centauri Carbon 2 Bed Fit)", 26, -32, "#346488", zoom_scale=0.45, lightsource=ls)

    ax3 = fig.add_subplot(2, 2, 3)
    ax3.set_facecolor("#ffffff")
    full_solid = solids["svt_intake_manifold_v2_1piece_full"]
    rot_x = full_solid.rotate([0.0, -90.0, 0.0])
    yz_polys = [np.column_stack([np.asarray(p)[:, 1], -np.asarray(p)[:, 0]]) for p in rot_x.slice(46.0).to_polygons()]
    _add_section_patches(ax3, yz_polys, facecolor="#4c5c6b", edgecolor="#1b2026", lw=0.9)
    sp_z = float(params["runners"]["spigot"]["center_z_mm"])
    boot_top_z = sp_z + 0.5 * float(params["runners"]["spigot"]["outer_height_mm"])
    ax3.axhline(boot_top_z, color="#c0392b", lw=1.3, ls="--", label=f"Top of 2\" Boot (+{boot_top_z:.1f} mm — Below FRPS/Strut Bar)")
    ax3.axhline(0.0, color="#999999", lw=0.6, ls=":")
    ax3.axvline(0.0, color="#999999", lw=0.6, ls=":")
    ax3.set_aspect("equal")
    ax3.set_xlim(-160, 75)
    ax3.set_ylim(-60, 110)
    ax3.grid(True, linestyle=":", alpha=0.5)
    ax3.legend(loc="lower right", fontsize=8)
    ax3.set_title("Section at Cyl 3 (X = +46 mm): Plenum Dropped -68 mm Below Boots", fontsize=10.8, fontweight="bold")
    ax3.set_xlabel("Y: Boots/Block (-Y) to Firewall (+Y) [mm]")
    ax3.set_ylabel("Z: Height [mm]")

    ax4 = fig.add_subplot(2, 2, 4)
    ax4.set_facecolor("#ffffff")
    _add_section_patches(ax4, [np.asarray(p) for p in full_solid.slice(sp_z).to_polygons()], facecolor="#2f5d80", edgecolor="#182a38", lw=0.9, alpha=0.88)
    for pts in [np.asarray(p) for p in full_solid.slice(0.0).to_polygons()]:
        closed = np.vstack([pts, pts[0]])
        ax4.plot(closed[:, 0], closed[:, 1], color="#c04b2b", lw=1.1, ls="--")
    for idx, xc in enumerate(params["runners"]["center_x_mm"], start=1):
        ax4.axvline(xc, color="#777777", lw=0.6, ls=":")
        ax4.text(xc, -156, f"Cyl {idx}\n({xc:+.0f})", ha="center", va="top", fontsize=8)
    ax4.axvline(0.0, color="#0d6e3f", lw=1.4, ls="-.")
    ax4.text(0.0, 62, "Split X=0", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#0d6e3f")
    ax4.text(215, -75, "TB -> -Y\n(Away from\nBrake Res)", ha="center", fontsize=8, color="#8b2500", fontweight="bold")
    ax4.set_aspect("equal")
    ax4.set_xlim(-210, 260)
    ax4.set_ylim(-172, 82)
    ax4.grid(True, linestyle=":", alpha=0.5)
    ax4.set_title("Plan Layout: Boot Spigots Z=+68 (Blue) & Plenum Z=0 (Dashed Red)", fontsize=10.8, fontweight="bold")
    ax4.set_xlabel("X: Cyl 1 (-X) to TB (+X) [mm]")
    ax4.set_ylabel("Y [mm]")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def render_exterior_closeup_png(meshes: dict, solids: dict, params: dict, out_path: Path):
    fig = plt.figure(figsize=(16, 12), facecolor="#f5f4f0")
    fig.suptitle("Stage-2 V2 Packaging & Exterior Transition Inspection", fontsize=15, fontweight="bold", y=0.97, color="#1f242b")
    gs = fig.add_gridspec(2, 2, hspace=0.28, wspace=0.22, left=0.06, right=0.97, top=0.91, bottom=0.06)

    full_mesh, right_mesh = meshes["svt_intake_manifold_v2_1piece_full"], meshes["svt_intake_manifold_v2_split_right_cyl3_4_tb"]
    full_solid = solids["svt_intake_manifold_v2_1piece_full"]
    ls = LightSource(azdeg=210, altdeg=48)

    ax1 = fig.add_subplot(gs[0, 0], projection="3d")
    _plot_mesh_panel(ax1, full_mesh, "Underside-Front View: Dropped Plenum, Root Fillets & Tie-Bars", -16, -95, "#3c4046", zoom_scale=0.40, lightsource=ls, hide_axes=True)

    ax2 = fig.add_subplot(gs[0, 1], projection="3d")
    _plot_mesh_panel(ax2, right_mesh, "Right Half: 32° Forward/+14° Up TB, Cable Boss & IACV (+Y Tap)", 26, -38, "#46586b", bounds_override=(np.array([15.0, -130.0, -45.0]), np.array([250.0, 75.0, 100.0])), zoom_scale=0.48, lightsource=ls)

    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor("#ffffff")
    rot_x = full_solid.rotate([0.0, -90.0, 0.0])
    polys3 = [np.column_stack([np.asarray(p)[:, 1], -np.asarray(p)[:, 0]]) for p in rot_x.slice(46.0).to_polygons()]
    _add_section_patches(ax3, polys3, facecolor="#4c5c6b", edgecolor="#161b22", lw=1.0, alpha=0.88)
    polys1 = [np.column_stack([np.asarray(p)[:, 1], -np.asarray(p)[:, 0]]) for p in rot_x.slice(-138.0).to_polygons()]
    for idx_p, p1 in enumerate(polys1):
        closed = np.vstack([p1, p1[0]])
        ax3.plot(closed[:, 0], closed[:, 1], color="#d95f02", lw=1.35, ls="--", label="Cyl 1 (X=-138)" if idx_p == 0 else None)
    ax3.axhline(93.4, color="#c0392b", lw=1.1, ls=":", label="Boot Top (+93.4 mm)")
    ax3.set_aspect("equal")
    ax3.set_xlim(-155, 62)
    ax3.set_ylim(-55, 105)
    ax3.grid(True, linestyle=":", alpha=0.5)
    ax3.legend(loc="upper right", fontsize=8.5)
    ax3.set_title("Conformal Rising Bellmouths: Cyl 3 (Solid) vs Cyl 1 (Dashed)", fontsize=10.5, fontweight="bold")
    ax3.set_xlabel("Y [mm]")
    ax3.set_ylabel("Z [mm]")

    sub = gs[1, 1].subgridspec(2, 1, hspace=0.38)
    ax4a = fig.add_subplot(sub[0, 0])
    ax4a.set_facecolor("#ffffff")
    _add_section_patches(ax4a, [np.asarray(p) for p in full_solid.slice(0.0).to_polygons()], facecolor="#2f5d80", edgecolor="#162836", lw=0.9)
    ax4a.set_aspect("equal")
    ax4a.set_xlim(-195, 230)
    ax4a.set_ylim(-90, 65)
    ax4a.grid(True, linestyle=":", alpha=0.5)
    ax4a.set_title("X-Y Slice at Z = 0 mm: C2 Tapered Plenum & Forward-Turning TB Throat", fontsize=10, fontweight="bold")
    ax4a.set_ylabel("Y [mm]")

    ax4b = fig.add_subplot(sub[1, 0])
    ax4b.set_facecolor("#ffffff")
    rot_y = full_solid.rotate([90.0, 0.0, 0.0])
    _add_section_patches(ax4b, [np.column_stack([np.asarray(p)[:, 0], -np.asarray(p)[:, 1]]) for p in rot_y.slice(-98.0).to_polygons()], facecolor="#1f7a68", edgecolor="#0f3d34", lw=0.9)
    ax4b.set_aspect("equal")
    ax4b.set_xlim(-175, 175)
    ax4b.set_ylim(10, 88)
    ax4b.grid(True, linestyle=":", alpha=0.5)
    ax4b.set_title("X-Z Slice at Y = -98 mm: SDF Tie-Bars Bridging Rising Runners", fontsize=10, fontweight="bold")
    ax4b.set_xlabel("X [mm]")
    ax4b.set_ylabel("Z [mm]")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def render_bellmouth_sections_png(mesh: trimesh.Trimesh, params: dict, root_audit: list[dict], out_path: Path):
    """Render Cyl 3 (s=10) and Cyl 4 (s=14) transverse root sections confirming elimination of sharp internal lips."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained")
    ang_deg = 175.37
    ang_rad = math.radians(ang_deg)
    ray = np.array([math.cos(ang_rad), math.sin(ang_rad)])
    for ax, (cyl, xc, st) in zip(axes, [(3, 46.0, 10.0), (4, 138.0, 14.0)]):
        tip, axis, *_ = runner_bezier_points(xc, params)
        lines = _section_2d(mesh, tip + st * axis, axis)
        hits = _ray_distances(lines, ray)
        ax.add_collection(LineCollection(lines, colors="#384452", linewidths=1.3))
        if len(hits) >= 2:
            pts = hits[:2, None] * ray
            ax.plot(*pts.T, "o-", color="#117864", markersize=4, lw=2.0, label=f"{hits[1]-hits[0]:.2f} mm continuous wall @ {ang_deg}°")
            c_xy = pts.mean(axis=0)
            ax.set(xlim=(c_xy[0] - 8, c_xy[0] + 8), ylim=(c_xy[1] - 7, c_xy[1] + 7), aspect="equal")
        rec = next(r for r in root_audit if r["cylinder"] == cyl)
        ax.set_title(f"Cyl {cyl} | {st:g} mm (min_wall={rec['min_pressure_wall_mm']:.2f} mm, all_span={rec['min_all_ray_span_mm']:.2f} mm)", fontsize=10, fontweight="bold")
        ax.set_xlabel("Local U (mm)")
        ax.set_ylabel("Local V (mm)")
        ax.grid(alpha=0.25)
        ax.legend(loc="lower left", fontsize=8.5)
    fig.suptitle("Stage-2 V2 Conformal Quarter-Circle Bellmouth Root Audit (Zero Sharp Internal Lips)", fontsize=11.5, fontweight="bold")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=170)
    plt.close(fig)


def render_1to1_svg(solids: dict[str, md.Manifold], params: dict, out_path: Path):
    spigot_sec = solids["svt_v2_runner_boot_fit_gauge"].slice(24.0).to_polygons()
    split_sec = solids["svt_intake_manifold_v2_split_left_cyl1_2"].rotate([0.0, -90.0, 0.0]).slice(-1.0).to_polygons()
    tb_key = "svt_v2_flat_face_iacv_fit_coupon" if "svt_v2_flat_face_iacv_fit_coupon" in solids else "svt_v2_tb_flange_fit_gauge"
    tb_sec = solids[tb_key].slice(2.0).to_polygons()
    iacv_sec = solids["svt_v2_iacv_flange_fit_gauge"].slice(2.0).to_polygons()

    sp_cfg = params["runners"]["spigot"]
    tb_cfg = params["throttle_body"]
    sp_out_w, sp_in_w = sp_cfg["outer_width_mm"], sp_cfg["outer_width_mm"] - 2.0 * sp_cfg["wall_thickness_mm"]
    tb_pitch = f"{tb_cfg['bolt_spacing_x_mm']:.0f}x{tb_cfg['bolt_spacing_y_mm']:.0f} mm Flat-Face" if tb_cfg.get("iacv_flange_feed") else f"{tb_cfg['bolt_spacing_x_mm']:.0f}x{tb_cfg['bolt_spacing_y_mm']:.0f} mm 4-Bolt Pattern"
    centers = [
        (f'Silicone Boot Spigot\n(Ø{sp_out_w:.1f} outer / Ø{sp_in_w:.1f} inner — 2" Boot)', spigot_sec, (55.0, 88.0), lambda p: (p[0], -p[1])),
        ("Center Split Flange\n(6x M6 + 2x 6mm Dowel + O-Ring)", split_sec, (195.0, 88.0), lambda p: (p[1], p[0])),
        (f"65mm Throttle Body Flange\n({tb_pitch})", tb_sec, (345.0, 88.0), lambda p: (p[0], -p[1])),
        ("2-Bolt Ford IACV Flange\n(46mm Bolts / Dual 13mm Ports)", iacv_sec, (465.0, 88.0), lambda p: (p[0], -p[1])),
    ]
    width_mm, height_mm = 530.0, 175.0
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width_mm}mm" height="{height_mm}mm" viewBox="0 0 {width_mm} {height_mm}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{width_mm * 0.5:.1f}" y="12" text-anchor="middle" font-family="sans-serif" font-size="6" font-weight="bold" fill="#111">2004 Focus SVT V2 Intake Manifold — 1:1 Interface Templates (mm)</text>',
    ]
    for label, polys, (cx, cy), map_fn in centers:
        for poly in polys:
            pts = " ".join(f"{cx + map_fn(p)[0]:.3f},{cy + map_fn(p)[1]:.3f}" for p in poly)
            lines.append(f'<polygon points="{pts}" fill="none" stroke="#1f4e79" stroke-width="0.35"/>')
        for idx, line in enumerate(label.split("\n")):
            lines.append(f'<text x="{cx}" y="{162 + idx * 5}" text-anchor="middle" font-family="sans-serif" font-size="4.2" fill="#333">{line}</text>')
    lines.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Export & Production Audit
# ---------------------------------------------------------------------------

def flat_face_checks(body: md.Manifold, tb_parts: dict, params: dict) -> tuple[dict, md.Manifold]:
    """Verify flat throttle mating face preserves >= 1.5 mm gasket support land and 6 internal openings."""
    face, axis = tb_parts["flange_face_center"], tb_parts["tb_axis"]
    tb_cfg = params["throttle_body"]
    u, v, shift = throttle_mounting_frame(axis, tb_cfg)
    frame = np.stack((u, v, axis))
    flange = body.transform(np.column_stack((frame, -frame @ (face + shift))))
    w, h = tb_cfg["flange_width_mm"] / 2.0 + 1.0, tb_cfg["flange_height_mm"] / 2.0 + 1.0
    window = box(-w, -h, w, h)
    cfg = tb_cfg["iacv_flange_feed"]
    first, divider = cfg["visible_throttle_seal_centerlines_uv_mm"]
    seal = LineString([*first, first[0]]).union(LineString(divider))
    profile_stats = {}
    reference_loops = []
    for depth in (0.1, 0.25, 1.1, 2.2):
        section = ShapelyPolygon()
        for loop in flange.slice(-depth).to_polygons():
            section = section.symmetric_difference(ShapelyPolygon(loop).intersection(window))
        assert isinstance(section, ShapelyPolygon) and section.is_valid and len(section.interiors) == 6, (depth, len(section.interiors))
        assert section.covers(seal), depth
        profile_stats[str(depth)] = {
            "seal_centerline_to_edge_mm": round(float(section.boundary.distance(seal)), 4),
            "openings": len(section.interiors),
        }
        if depth == 0.1:
            reference_loops = [np.asarray(section.exterior.coords[:-1]), *[np.asarray(hole.coords[:-1]) for hole in section.interiors]]
    assert profile_stats["0.1"]["seal_centerline_to_edge_mm"] >= 1.5, profile_stats
    return profile_stats, md.CrossSection(reference_loops, md.FillRule.EvenOdd).extrude(4.0)


def rear_socket_checks(body: md.Manifold, params: dict) -> list[dict]:
    """Verify Ø12.4 mm rear socket clearance and >= 99.5% washer annulus support on all 4 TB bolts."""
    *_, back, face, axis = tb_neck_bezier_points(params)
    u = np.cross([0.0, 0.0, 1.0], axis)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    directions = np.column_stack((u, v))
    tb_cfg = params["throttle_body"]
    bx, by = tb_cfg["bolt_spacing_x_mm"] / 2.0, tb_cfg["bolt_spacing_y_mm"] / 2.0
    bore_offset = np.asarray(tb_cfg.get("bore_from_bolt_grid_uv_mm", [0.0, 0.0]), dtype=np.float64)
    bolt_radius = tb_cfg["bolt_hole_diameter_mm"] / 2.0
    overlaps = []
    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        center = back + directions @ (np.array([sx * bx, sy * by]) - bore_offset)
        probe = make_cylinder_along(center - 12.5 * axis, center - 0.3 * axis, 6.2, 24)
        seat = make_cylinder_along(center + 0.04 * axis, center + 0.28 * axis, 6.2, 72)
        pilot = make_cylinder_along(center - axis, center + axis, bolt_radius + 0.02, 72)
        annulus = seat - pilot
        overlaps.append({
            "bolt_uv_signs": [sx, sy],
            "interference_mm3": round(abs(float((body ^ probe).volume())), 4),
            "rear_washer_annulus_support_fraction": round(float((body ^ annulus).volume() / annulus.volume()), 6),
        })
    return overlaps


def split_socket_checks(solids: dict, split_x: float) -> list[dict]:
    split_parts = solids["_split_parts"]
    air = m_union([solids["_plenum_inner_cavity"], *solids["_runner_bores"]])
    halves = (
        ("left", -1, solids["svt_intake_manifold_v2_split_left_cyl1_2"]),
        ("right", 1, solids["svt_intake_manifold_v2_split_right_cyl3_4_tb"]),
    )
    clearance = 4.0
    start = split_parts["spot_start_mm"]
    reach = split_parts["spot_reach_mm"]
    radius = split_parts["spot_radius_mm"]
    checks = []
    for angle, y, z in split_parts["bolt_centers"]:
        for side, sign, half in halves:
            tool = make_cylinder_along(
                np.array([split_x + sign * (start + 0.28), y, z]),
                np.array([split_x + sign * reach, y, z]),
                radius - 0.3,
                segments=64,
            )
            # Envelope the recess in the radial and axial directions so a
            # pocket that merely clears the air passage still fails the check.
            guard = make_cylinder_along(
                np.array([split_x + sign * (start - clearance), y, z]),
                np.array([split_x + sign * (reach + clearance), y, z]),
                radius + clearance,
                segments=64,
            )
            interference = (tool ^ half).volume()
            air_overlap = (guard ^ air).volume()
            assert interference < 0.1, f"{side} {angle:g}° split screw blocks tool access"
            assert air_overlap < 1e-4, f"{side} {angle:g}° split screw recess is too close to the air path"
            checks.append({
                "side": side,
                "angle_deg": angle,
                "center_yz_mm": [round(y, 3), round(z, 3)],
                "guard_mm": clearance,
                "guard_overlap_with_air_mm3": round(air_overlap, 6),
                "socket_interference_mm3": round(interference, 6),
            })
    assert (split_parts["hole_cutters"] ^ air).volume() < 1e-4, "Split hardware opens into the air path"
    return checks


def export_split_stl(solid: md.Manifold, path: Path) -> trimesh.Trimesh:
    # STL writes float32 vertices without indices. Merge coincident coordinates
    # before dropping any triangles whose vertices collapse during conversion.
    indexed = solid.to_mesh64()
    vertices, inverse = np.unique(indexed.vert_properties[:, :3].astype(np.float32),
                                  axis=0, return_inverse=True)
    faces = inverse[indexed.tri_verts]
    collapsed = np.any(faces == np.roll(faces, 1, axis=1), axis=1)
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces[~collapsed], process=False)
    mesh.remove_unreferenced_vertices()
    mesh.export(path)
    saved = trimesh.load_mesh(path)
    if not (saved.is_volume and saved.body_count == 1 and len(saved.faces) == len(mesh.faces)):
        raise ValueError(f"STL reload did not produce one closed volume: {path.name}")
    return saved


def compute_iacv_duct_loss_screens(d_mm: float, length_mm: float) -> list[dict]:
    """Compressible Colebrook + minor-loss screen at 0.587, 0.85, and 1.39 lb/min (K=2, 5, 10)."""
    d_m = d_mm * 1e-3
    a_m2 = math.pi * 0.25 * d_m * d_m
    p0 = 101325.0
    rho0 = p0 / (287.058 * 320.0)
    mu = 1.94e-5
    eps = 0.00015
    rows = []
    for lbmin in (0.587, 0.85, 1.39):
        mdot = lbmin * 0.45359237 / 60.0
        v = mdot / (rho0 * a_m2)
        re = rho0 * v * d_m / mu
        f = 1.0 / (-1.8 * math.log10((eps / (3.7 * d_m)) ** 1.11 + 6.9 / max(re, 3000.0))) ** 2
        for k_min in (2, 5, 10):
            k_tot = k_min + f * (length_mm * 1e-3 / d_m)
            rhs = k_tot * rho0 * v * v * p0
            dp_kpa = None if p0 * p0 <= rhs else round((p0 - math.sqrt(p0 * p0 - rhs)) * 1e-3, 3)
            rows.append({"airflow_lbmin": lbmin, "airflow_gs": round(mdot * 1000.0, 2), "k_minor": k_min, "reynolds": round(re, 0), "dp_kpa": dp_kpa})
    return rows


def main():
    params = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
    STL_DIR.mkdir(parents=True, exist_ok=True)
    FITMENT_DIR.mkdir(parents=True, exist_ok=True)

    solids = assemble_all(params)
    full_body = solids["svt_intake_manifold_v2_1piece_full"]
    tb_parts = solids["_tb_parts"]
    iacv_parts = solids["_iacv_parts"]
    iacv_route = solids["_iacv_route"]
    cable_parts = solids["_cable_parts"]

    flat_face_stats = None
    if iacv_route is not None and params["throttle_body"].get("iacv_flange_feed", {}).get("visible_throttle_seal_centerlines_uv_mm"):
        flat_face_stats, coupon_solid = flat_face_checks(full_body, tb_parts, params)
        solids["svt_v2_flat_face_iacv_fit_coupon"] = coupon_solid

    meshes: dict[str, trimesh.Trimesh] = {}
    manifest_parts: dict[str, dict] = {}
    printers = params["printers"]
    cc2, e3 = printers["centauri_carbon_2"], printers["ender_3_s1_pro"]

    for name, solid in solids.items():
        if name.startswith("_"):
            continue
        stl_path = STL_DIR / f"{name}.stl"
        if "_split_" in name:
            mesh = export_split_stl(solid, stl_path)
        else:
            mesh = manifold_to_trimesh(solid)
            assert mesh.is_volume and mesh.body_count == 1, f"{name} failed mesh integrity check"
            mesh.export(stl_path)
        meshes[name] = mesh

        sha256 = hashlib.sha256(stl_path.read_bytes()).hexdigest()
        bmin, bmax = mesh.bounds[0], mesh.bounds[1]
        ext = bmax - bmin
        manifest_parts[name] = {
            "file": f"stl/{name}.stl",
            "sha256": sha256,
            "is_watertight": bool(mesh.is_watertight),
            "is_volume": bool(mesh.is_volume),
            "body_count": int(mesh.body_count),
            "triangle_count": int(len(mesh.faces)),
            "extents_mm": [round(float(v), 2) for v in ext],
            "bounds_min_mm": [round(float(v), 2) for v in bmin],
            "bounds_max_mm": [round(float(v), 2) for v in bmax],
            "solid_volume_cm3": round(float(mesh.volume) / 1000.0, 2),
            "fits_centauri_carbon_2_256": bool(ext[0] <= cc2["bed_x_mm"] and ext[1] <= cc2["bed_y_mm"] and ext[2] <= cc2["bed_z_mm"]),
            "fits_ender_3_s1_pro_220": bool(ext[0] <= e3["bed_x_mm"] and ext[1] <= e3["bed_y_mm"] and ext[2] <= e3["bed_z_mm"]),
        }

    full_mesh = meshes["svt_intake_manifold_v2_1piece_full"]

    # 1) Single continuous C-section check across all 4 cylinders
    rot_x = solids["svt_intake_manifold_v2_1piece_full"].rotate([0.0, -90.0, 0.0])
    for xc_check in params["runners"]["center_x_mm"]:
        polys_chk = [ShapelyPolygon(p) for p in rot_x.slice(xc_check).to_polygons() if len(p) >= 3]
        assert len(polys_chk) == 1 and polys_chk[0].area > 1500.0 and polys_chk[0].is_valid, f"Section X={xc_check} invalid"

    # 2) Bed fit on CC2 (256 mm cube)
    for half_name in ("svt_intake_manifold_v2_split_left_print_oriented", "svt_intake_manifold_v2_split_right_print_oriented"):
        assert manifest_parts[half_name]["fits_centauri_carbon_2_256"], f"{half_name} exceeds CC2 256 mm bed: {manifest_parts[half_name]['extents_mm']}"

    # 3) Split socket access and clearance to the plenum and runner bores.
    split_sockets = split_socket_checks(solids, float(params["center_split"]["split_x_mm"]))

    tb_sockets = rear_socket_checks(solids["svt_intake_manifold_v2_split_right_cyl3_4_tb"], params)
    assert all(p["interference_mm3"] < 0.05 and p["rear_washer_annulus_support_fraction"] >= 0.995 for p in tb_sockets), f"TB rear socket check failed: {tb_sockets}"

    # 4) Internal IACV feed route clearances & compressible flow loss screen
    route_checks = None
    iacv_loss_screens = None
    if iacv_route is not None:
        air = m_union([solids["_plenum_inner_cavity"], tb_parts["tb_bore"]])
        duct, rib = iacv_route["inner"], iacv_route["outer"]
        outer_trim = m_union([tb_parts["outer"], rib, iacv_parts["outer"]])
        cable_upper = cable_parts["outer"].trim_by_plane([0.0, 0.0, 1.0], cable_parts["top_z"] - 3.0) if cable_parts is not None else None
        inside_plane = float((-tb_parts["tb_axis"]) @ tb_parts["flange_face_center"])
        capped_feed = duct.trim_by_plane(-tb_parts["tb_axis"], inside_plane + 0.02)
        feed_obstruction = abs(float((full_body ^ capped_feed).volume()))
        assert feed_obstruction < 0.02, f"Solid in capped IACV feed: {feed_obstruction}"
        route_checks = {
            "connected_duct_components": len(duct.decompose()),
            "centerline_length_mm": round(iacv_route["centerline_length_mm"], 2),
            "min_bend_radius_mm": round(iacv_route["min_bend_radius_mm"], 2),
            "duct_diameter_mm": float(params["throttle_body"]["iacv_flange_feed"]["duct_diameter_mm"]),
            "supply_pocket_intersection_mm3": round(float((duct ^ iacv_parts["supply"]).volume()), 2),
            "main_air_to_feed_mm": round(float(duct.min_gap(air, 30.0)), 3),
            "bracket_pilots_to_feed_mm": round(float(cable_parts["cutters"].min_gap(duct, 30.0)), 3) if cable_parts is not None else None,
            "iacv_bolts_and_outlet_to_feed_mm": round(float((iacv_parts["cutters"] - iacv_parts["supply"]).min_gap(duct, 30.0)), 3),
            "added_rib_to_cable_post_tops_mm": round(float(rib.min_gap(cable_upper, 30.0)), 3) if cable_upper is not None else None,
            "flange_holes_to_feed_mm": round(float(iacv_route["bolt_holes"].min_gap(duct, 30.0)), 3),
            "socket_clearance_to_feed_mm": round(float(iacv_route["sockets"].min_gap(duct, 30.0)), 3),
            "iacv_mounting_face_to_duct_mm": round(float(iacv_route["iacv_deck_guard"].min_gap(duct, 30.0)), 3),
            "outside_covered_duct_mm3": round(float((duct.trim_by_plane(-tb_parts["tb_axis"], inside_plane + 0.05) - outer_trim).volume()), 4),
            "solid_in_capped_iacv_feed_mm3": round(feed_obstruction, 6),
        }
        assert route_checks["connected_duct_components"] == 1 and route_checks["supply_pocket_intersection_mm3"] > 100.0
        assert route_checks["outside_covered_duct_mm3"] < 0.005
        gap_keys = ["main_air_to_feed_mm", "iacv_bolts_and_outlet_to_feed_mm", "flange_holes_to_feed_mm", "socket_clearance_to_feed_mm", "iacv_mounting_face_to_duct_mm"]
        if cable_parts is not None:
            gap_keys.append("bracket_pilots_to_feed_mm")
        gaps = [route_checks[k] for k in gap_keys]
        assert min(gaps) >= 4.5, f"IACV feed clearance < 4.5 mm: {route_checks}"
        iacv_loss_screens = compute_iacv_duct_loss_screens(route_checks["duct_diameter_mm"], route_checks["centerline_length_mm"])
        assert all(row["dp_kpa"] is not None for row in iacv_loss_screens), f"IACV choked in stress case: {iacv_loss_screens}"

    # 5) Zero-leak runner-bore containment check (ensures no bellmouth lip gouges outside runner/plenum walls)
    tip_y_chk = float(params["runners"]["spigot"]["tip_y_mm"])
    for idx_r, (r_out_s, r_in_s) in enumerate(zip(solids["_runner_outers"], solids["_runner_bores"]), start=1):
        ib_trim = r_in_s.trim_by_plane([0.0, 1.0, 0.0], tip_y_chk + 1.0)
        leak_vol = float((ib_trim - m_union([solids["_plenum_inner_cavity"], solids["_tb_bore_solid"], r_out_s])).volume())
        assert leak_vol < 0.05, f"Cyl {idx_r} runner bore leaks outside shell: {leak_vol:.3f} mm3"

    # 6) Codex 72-ray transverse runner root wall audit (all 4 cyls x 12 stations)
    root_audit = audit_runner_root_walls_72ray(full_mesh, params)
    for rec in root_audit:
        assert rec["min_pressure_wall_mm"] >= 4.5, f"Cyl {rec['cylinder']} thin pressure wall: {rec}"
        assert rec["min_all_ray_span_mm"] >= 2.5, f"Cyl {rec['cylinder']} thin internal chord: {rec}"

    # 6) Codex 468-ray 2D IACV pocket floor audit
    iacv_audit = audit_iacv_floor_468ray(full_mesh, params)
    assert iacv_audit["samples"] == 468 and iacv_audit["min_wall_mm"] >= 4.5, f"IACV 468-ray audit failed: {iacv_audit}"

    # 7) Cable bracket boss wall audit
    cable_audit = audit_cable_boss_walls(solids, params)
    assert cable_audit is None or cable_audit["min_solid_wall_to_bore_mm"] >= 4.5, f"Cable boss thin wall: {cable_audit}"

    # 8) Real-STL 3D flood-fill audit & zero-decimation close-up renders
    flood_audit = audit_real_stl_3d_flood_fill(full_mesh, params, tb_parts, iacv_route)
    render_tb_iacv_slicer_closeups(full_mesh, params, tb_parts, FITMENT_DIR / "07_tb_iacv_slicer_closeups.png")

    pl_mesh = manifold_to_trimesh(solids["_plenum_inner_cavity"])
    plenum_liters = round(float(pl_mesh.volume) / 1_000_000.0, 3)

    manifest = {
        "vehicle": params["metadata"]["vehicle"],
        "revision": params["metadata"]["revision"],
        "plenum_internal_volume_liters": plenum_liters,
        "runner_pitch_mm": params["runners"]["pitch_mm"],
        "spigot_outer_mm": [params["runners"]["spigot"]["outer_width_mm"], params["runners"]["spigot"]["outer_height_mm"]],
        "spigot_inner_mm": [params["runners"]["spigot"]["outer_width_mm"] - 2.0 * params["runners"]["spigot"]["wall_thickness_mm"], params["runners"]["spigot"]["outer_height_mm"] - 2.0 * params["runners"]["spigot"]["wall_thickness_mm"]],
        "throttle_body_bore_mm": params["throttle_body"]["bore_diameter_mm"],
        "runner_root_wall_audit": root_audit,
        "iacv_floor_468ray_audit": iacv_audit,
        "cable_bracket_boss_audit": cable_audit,
        "parts": manifest_parts,
    }
    (STL_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (STL_DIR / "geometry_validation.json").write_text(json.dumps({
        "revision": params["metadata"]["revision"],
        "split_sockets": split_sockets,
        "rear_sockets": tb_sockets,
        "flat_face_sections": flat_face_stats,
        "seal_land_support": tb_parts.get("seal_land_support"),
        "flange_back_blend": tb_parts.get("flange_back_blend"),
        "iacv_route_clearances": route_checks,
        "iacv_duct_loss_screens": iacv_loss_screens,
        "runner_root_wall_audit": root_audit,
        "iacv_floor_468ray_audit": iacv_audit,
        "cable_bracket_boss_audit": cable_audit,
        "real_stl_3d_flood_audit": flood_audit,
    }, indent=2) + "\n", encoding="utf-8")

    render_overview_png(meshes, solids, params, FITMENT_DIR / "01_intake_manifold_v2_overview.png")
    render_1to1_svg(solids, params, FITMENT_DIR / "02_interfaces_1to1_template_v2.svg")
    render_exterior_closeup_png(meshes, solids, params, FITMENT_DIR / "05_exterior_transitions_closeup.png")
    render_bellmouth_sections_png(full_mesh, params, root_audit, FITMENT_DIR / "06_bellmouth_internal_sections.png")

    print(f"Generated {len(meshes)} V2 STLs and rechecked the four split-half files. Plenum volume: {plenum_liters:.3f} L")
    print(f"IACV 468-ray floor: center={iacv_audit['centerline_wall_mm']} mm, min={iacv_audit['min_wall_mm']} mm")
    print(f"Cable boss wall: {cable_audit}")
    if route_checks:
        print(f"IACV feed Ø{route_checks['duct_diameter_mm']} mm: L={route_checks['centerline_length_mm']} mm, Rmin={route_checks['min_bend_radius_mm']} mm, minGap={min(route_checks[k] for k in ('main_air_to_feed_mm', 'iacv_bolts_and_outlet_to_feed_mm', 'flange_holes_to_feed_mm', 'socket_clearance_to_feed_mm', 'iacv_mounting_face_to_duct_mm')):.3f} mm")
    for rec in root_audit:
        print(f"  Cyl {rec['cylinder']} root audit: press_wall_min={rec['min_pressure_wall_mm']} mm, all_ray_min={rec['min_all_ray_span_mm']} mm")
    for pname, info in manifest_parts.items():
        print(f"  {pname}: {info['extents_mm']} mm | vol={info['solid_volume_cm3']} cm3 | CC2={info['fits_centauri_carbon_2_256']}")


if __name__ == "__main__":
    main()
