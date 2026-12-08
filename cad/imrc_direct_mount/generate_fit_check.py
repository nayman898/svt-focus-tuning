"""Export the Focus SVT direct-link IMRC fit fixture in millimeters."""

from pathlib import Path

from build123d import (
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    FontStyle,
    Locations,
    Mode,
    Plane,
    Polygon,
    Pos,
    RectangleRounded,
    SlotOverall,
    Text,
    export_step,
    export_stl,
    extrude,
)


HERE = Path(__file__).resolve().parent

# Fit fixture defaults. Replace the mounting coordinates with measurements
# taken on the car and on the donor actuator.
ENGINE_SLOT_CENTERS = ((32, -16), (32, 16))
ENGINE_SLOT_ROTATION = 90
ENGINE_SLOT_TRAVEL = 16
ENGINE_SLOT_WIDTH = 8.8
ACTUATOR_SLOT_CENTERS = ((-39, -23), (-4, -23), (-24, -11))
ACTUATOR_SLOT_TRAVEL = 16
ACTUATOR_SLOT_WIDTH = 5.5

BASE_THICKNESS = 5
STAND_X = -19
STAND_FOOT_HOLE_Y = 4
STAND_WALL_Y = -11
WALL_THICKNESS = 5
INTERFACE_HOLE_X = (-11, 11)
STAND_SLOT_Z = 24
CARRIER_HOLE_Z = 12
M5_CLEARANCE = 5.5
STAND_TRAVEL = 18


def slots(centers, travel, width, rotation=0):
    """Add slots to the active sketch. Travel is between end-arc centers."""
    with Locations(*centers):
        SlotOverall(travel + width, width, rotation=rotation)


def base_plate():
    with BuildPart() as part:
        with BuildSketch():
            RectangleRounded(122, 70, 5)
        extrude(amount=BASE_THICKNESS)
        with BuildSketch():
            slots(ENGINE_SLOT_CENTERS, ENGINE_SLOT_TRAVEL,
                  ENGINE_SLOT_WIDTH, ENGINE_SLOT_ROTATION)
            slots([(STAND_X + x, 0) for x in INTERFACE_HOLE_X],
                  STAND_TRAVEL, M5_CLEARANCE, 90)
            # Optional attachment for a separate lever-switch tab.
            slots([(51, -6), (51, 6)], 8, 3.5)
        extrude(amount=BASE_THICKNESS, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(BASE_THICKNESS)):
            with Locations((-23, 23)):
                Text("FIT ONLY", 6, font="Arial", font_style=FontStyle.BOLD)
        extrude(amount=-0.6, mode=Mode.SUBTRACT)
    return part.part


def height_bracket():
    with BuildPart() as part:
        with BuildSketch():
            RectangleRounded(42, 32, 3)
        extrude(amount=5)
        with BuildSketch(Plane.XY.offset(4)):
            with Locations((0, STAND_WALL_Y)):
                RectangleRounded(42, WALL_THICKNESS, 0.6)
        extrude(amount=38)
        for rib_x in (-20, 17):
            with BuildSketch(Plane.YZ.offset(rib_x)):
                Polygon((-9, 4), (13, 4), (-9, 38), align=None)
            extrude(amount=3)
        with BuildSketch():
            with Locations(*[(x, STAND_FOOT_HOLE_Y) for x in INTERFACE_HOLE_X]):
                Circle(M5_CLEARANCE / 2)
        extrude(amount=5, mode=Mode.SUBTRACT)

        # Plane.XZ faces -Y. Start in front of the wall and cut through it.
        with BuildSketch(Plane.XZ.offset(7.5)):
            slots([(x, STAND_SLOT_Z) for x in INTERFACE_HOLE_X],
                  STAND_TRAVEL, M5_CLEARANCE, 90)
        extrude(amount=7, mode=Mode.SUBTRACT)
    return part.part


def actuator_carrier():
    with BuildPart() as part:
        with BuildSketch():
            with Locations((-20, -18)):
                RectangleRounded(76, 36, 3)
        extrude(amount=5)
        with BuildSketch(Plane.XZ):
            with Locations((0, 12)):
                RectangleRounded(40, 24, 2)
        extrude(amount=WALL_THICKNESS)
        with BuildSketch():
            slots(ACTUATOR_SLOT_CENTERS, ACTUATOR_SLOT_TRAVEL, ACTUATOR_SLOT_WIDTH)
        extrude(amount=5, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XZ):
            with Locations(*[(x, CARRIER_HOLE_Z) for x in INTERFACE_HOLE_X]):
                Circle(M5_CLEARANCE / 2)
        extrude(amount=WALL_THICKNESS, mode=Mode.SUBTRACT)
    return part.part


def export_models():
    base = base_plate()
    stand = height_bracket()
    carrier = actuator_carrier()
    parts = [
        ("01_engine_base", base),
        ("02_height_bracket", stand),
        ("03_actuator_carrier", carrier),
    ]
    for name, part in parts:
        if not part.is_valid or len(part.solids()) != 1:
            raise ValueError(f"{name} must be a valid single solid")
        if not export_stl(part, HERE / f"{name}.stl"):
            raise OSError(f"STL export failed for {name}")

    stand_y = -STAND_FOOT_HOLE_Y
    stand_at_base = Pos(STAND_X, stand_y, BASE_THICKNESS) * stand
    carrier_at_stand = Pos(
        STAND_X,
        stand_y + STAND_WALL_Y - WALL_THICKNESS / 2,
        BASE_THICKNESS + STAND_SLOT_Z - CARRIER_HOLE_Z,
    ) * carrier
    components = (base, stand_at_base, carrier_at_stand)
    colors = ("#31526d", "#e0a44b", "#429683")
    for (name, _), component, color in zip(parts, components, colors):
        component.label = name
        component.color = Color(color)
    assembly = Compound(label="Focus SVT IMRC fit fixture", children=components)
    if not export_step(assembly, HERE / "assembled_fit_fixture.step"):
        raise OSError("Assembly STEP export failed")


if __name__ == "__main__":
    export_models()
