# Request for quote: stoprock case (2 TPU parts)

A protective case for a small handheld timer (an M5Stack CoreInk, 40 x 56 x 16 mm). Two parts that
fit together around the device; we glue them ourselves after printing. **Prototype**: the first order
is for fit testing, and the design will likely change once printed.

## Files

| File | Part | Size (mm, as oriented in the file) | Volume | Approx. weight (TPU) |
|---|---|---|---|---|
| `stoprock-case-tub.stl` | Tub: back and walls, two buttons, openings, strap tunnel, 4 corner cord holes, logo on the back | 50.0 x 66.0 x 23.2 | 17.6 cm³ | 21 g |
| `stoprock-case-bezel.stl` | Bezel: front frame with beveled screen opening, faceted front, 4 corner cord holes | 44.0 x 60.0 x 5.1 | 4.4 cm³ | 5 g |

Units are millimetres. Both files are already oriented for printing, each standing on its flat back
(the bezel's faceted front facing up). `preview.png` shows both parts and how they fit.

## Material and finish

- **TPU, Shore 90A** (FDM), **white**, to match the white device it holds. We test-printed 95A and
  90A, and the softer 90A is the one we want. If you also print TPU by SLS (naturally white, about
  88-90A), please quote that too, and say which you'd recommend for the features below. (MJF TPU usually comes grey or dyed black, so it doesn't suit the colour.)
- Solid parts: **100% infill** (or enough perimeters that the thin features are solid).
- Layer height 0.2 mm or finer. Standard as-printed finish; no painting.
- Tolerance ±0.2 mm or better where possible. The pocket the device sits in is drawn with only
  0.05 mm clearance (the TPU stretches round it): please print it to size, not with extra clearance.

## Features to be aware of

- **Buttons** (top, and right side): each is a small pad standing 4 mm out of a solid, flush outer
  wall (no slits), backed by an interior pocket that thins the wall membrane to **0.9 mm**. Both
  interior button pusher tabs have **45-degree underside ramps** so they print gradually upward
  from the inner membrane wall with no flat overhangs and **no interior support material needed**.
- **Faceted front & beveled screen opening**: the bezel's front is made of flat triangular planes
  at different angles (a cut-gem look) with a `2.3 mm` outward-flaring bevel around the `30 x 30 mm`
  screen opening (`0.6 mm` vertical lip at the print bed). It prints flat with zero overhangs;
  please keep the facet and bevel edges crisp.
- **Joint & closing tabs**: round the bottom of the bezel's side runs a small triangular bead: its
  flat underside continues the bezel's back (so it prints on the bed), its top a 45-degree slope,
  0.28 mm proud. It sits in a matching 0.45 mm triangular groove at the foot of the tub's rim, leaving
  a 0.12 mm line for glue along the slope (the parts are glued, not snapped). Above it, from the
  groove up to the rim's top (about 2 mm), the bezel's sides meet the rim's inner wall with **no
  clearance**, so the seam is flush on the outside: please print the bezel's outline and the rim's
  inner wall to size. On both the right side (over
  the rocker window) and the bottom (over the USB-C U-slot), the bezel has flat `2.5 mm` closing
  tabs that print flat from `Z = 0` and rest on matching `1.0 mm` horizontal bridge shelves on the
  tub rim.
- **Rocker window** (right side): an open-top opening round the device's dial wheel, about 27 x 16 mm
  at the outer face and 19.5 x 11 mm at the inner, its sides at 45 degrees. Its top is closed by the
  bezel's flat right tab.
- **USB-C opening** (bottom): an open-top `13.35 mm` wide U-slot closed at the top by the bezel's
  `15.35 x 2.5 mm` bottom tab, eliminating horizontal bridging over the USB port.
- **Strap tunnel**: a `21 x 2.0 mm` tunnel runs across the back, flush with the inner cavity floor
  (`Z = 2.70–4.70 mm`), open at both sides for a lanyard or broom-handle strap. Leave the tunnel
  clear; the back should be fully solid.
- **Cord holes**: four Ø 4.85 mm holes straight through the back (4.7 mm thick) and the bezel, at
  all four corners (top and bottom), for a lanyard in either upright or inverted orientation.
  Vertical in the print orientation.
- **Speaker ports**: two small `1.0 x 1.8 mm` vertical holes (`1.5 mm` center pillar) in the top
  wall, matched to the CoreInk's buzzer openings.
- **Logo**: the `stoprock` wordmark is cleanly debossed `0.5 mm` into the flat back (which is the
  face the tub prints on), centered diagonally to clear all four corner holes. Please keep the
  lettering crisp (a smooth bed or textured sheet are both fine).
- Other openings: a Ø 1.8 mm reset pinhole through the back's outer skin into the strap tunnel.
- Other overhangs are small: the groove round the tub's rim (0.45 mm, its roof at 45 degrees; the bezel's bead has a flat base on the bed), and the undersides of the two 4 mm
  outer button pads (they flare at 45 degrees out of the wall).

## Quantities to quote

| Sets (1 tub + 1 bezel) | |
|---|---|
| 2 | prototype |
| 10 | |
| 50 | |

Please include: price per set at each quantity, setup fees, lead time, and shipping.

## Questions welcome

If any feature is too fine for your process (the 0.9 mm button membranes or 1.0 mm speaker ports,
most likely), please say what you'd change.
