# Focus SVT direct-link IMRC fit fixture

This is an engine-off packaging prototype for the factory dual-stage manifold.
It places a vacuum diaphragm beside the runner lever, where a short link can
pull at the original cable pickup. Ford's design uses a spring to return
the lever to the short-runner position. The replacement should pull the
lever to long with vacuum applied and let the stock spring return it
when vented.
[Ford SVT training manual, pp. 3-38–3-40](https://www.terminator-cobra.com/SVT%20Training%202003.pdf)

The engine bolt pattern, available space, and actuator mounting pattern still
need to be measured. Use the prints on a cold, stopped engine and remove them
before starting it. Once the geometry is verified, the bracket that carries
the actuator and linkage load should be made in metal.

## Print and assemble

Print at 100% in millimeters, flat as exported. For an engine-off trial, PLA
or PETG with a 0.20 mm layer height and four perimeters is a starting point.
The two upright pieces have short bridges across the horizontal M5 openings.
Check that the hardware passes through freely before fitting.

| File | Purpose |
| --- | --- |
| [01_engine_base.stl](01_engine_base.stl) | Print first. Two 8.8 mm engine-mount slots use a provisional 32 mm center spacing, adjustable from 16 to 48 mm along the same line. The small pair of slots near the forward edge is a provision for a future switch tab. |
| [02_height_bracket.stl](02_height_bracket.stl) | Slides 18 mm across the base and provides 18 mm of height adjustment for the carrier. |
| [03_actuator_carrier.stl](03_actuator_carrier.stl) | Three provisional 5.5 mm slots give 16 mm of fore-aft travel at each actuator mounting point. |
| [assembled_fit_fixture.step](assembled_fit_fixture.step) | The three pieces in their nominal installed relationship. |

Fasten the height bracket to the base with two M5 × 20 mm screws, washers,
and nuts. Put the carrier against the outside face of the upright and fasten
it with two more M5 × 20 mm screws, washers, and nuts. The fixture's own M5
hardware is separate from the vehicle hardware. Verify the factory bolt
thread, engagement, and underlying seating surface before attaching the base.

## Fit it to the car

1. Hold the base against candidate engine-side mounting points near the lever.
   Orient the small switch slots toward the lever. Check that the base can sit
   flat on two existing mounting points without bearing on the plenum, fuel
   rail, or throttle cable. Record the hole centers and the bolt diameters.
2. Measure the runner lever pivot and original cable pickup in both stop
   positions, using the base mating face as the reference plane. Record the
   peak pull force along the original cable direction. Check the available
   width and depth before choosing where to place the diaphragm.
3. If trialing a Dorman 911-927, measure its mounting points, rod-eye size,
   travel, and pull force on the bench. The carrier uses adjustable slots
   pending those measurements. Line up the proposed rod near the tangent to
   the lever at mid-travel and use a swivel joint to accommodate the arc.
   [Donor actuator](https://www.dormanproducts.com/p-130284-911-927.aspx)
4. With the engine off, check the full runner sweep and that the throttle
   opens and returns freely at both runner stops. Check access for all nuts
   and room for a short vacuum hose. The later switch tab needs to read the
   runner lever with room for the lever to reach its factory stops.

Edit the slot coordinates at the top of
[generate_fit_check.py](generate_fit_check.py) and run
`python generate_fit_check.py` with build123d installed to regenerate all
three STLs and the assembled STEP file. The base is the XY plane, with +X
toward the lever and +Z away from its mounting face.
