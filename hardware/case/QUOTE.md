# Request for quote: stoprock case (2 TPU parts)

A protective case for a small handheld timer (an M5Stack CoreInk, 40 x 56 x 16 mm). Two parts that
fit together around the device; we glue them ourselves after printing. **Prototype**: the first order
is for fit testing, and the design will likely change once printed.

## Files

| File | Part | Size (mm, as oriented in the file) | Volume | Approx. weight (TPU) |
|---|---|---|---|---|
| `stoprock-case-tub.stl` | Tub: back and walls, two buttons, openings, strap tunnel, cord holes, logo on the back | 50.0 x 66.0 x 23.2 | 17.9 cm³ | 22 g |
| `stoprock-case-bezel.stl` | Bezel: front frame round the screen, faceted front | 44.0 x 59.1 x 5.1 | 4.9 cm³ | 6 g |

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

- **Buttons** (top, and right side): each is a small pad standing 4 mm out of the wall, on a strip
  of the wall freed by **two slits**, one above it and one below. The slits go through the wall at
  45 degrees and are about **0.5 mm** wide (square to their faces), with rounded ends; inside, a
  pocket thins each strip to **0.7 mm**. The slits need to come out open (not fused), and please
  **don't put support in them or under the strips**: tearing it out would tear a strip. Nothing
  there should need it (the slits' roofs are at 45 degrees).
- **Faceted front**: the bezel's front is made of flat triangular planes at different angles (a
  cut-gem look). The facets are part of the design: please keep their edges crisp.
- **Joint**: a 0.4 mm bead round the bezel's edge sits in a matching groove inside the tub's rim,
  with no clearance (the parts are glued, not snapped). On the right side the bezel has a tab that
  reaches out to the case's outer face, over the rocker window.
- **Rocker window** (right side): an opening round the device's dial wheel, about 27 x 16 mm at the
  outer face and 19.5 x 11 mm at the inner, its sides at 45 degrees all round. Its top is formed by
  the bezel's tab, its rounded corners all in the bezel.
- **Strap tunnel**: a 21 x 2 mm tunnel runs across the back, open at both sides, for a lanyard or a
  strap round a broom handle. In the print orientation its roof is a 21 mm bridge: please support
  it if your process needs to, and leave the tunnel clear. It will be pulled on, so the back should
  be fully solid.
- **Cord holes**: two Ø 4.85 mm holes straight through the back (4.5 mm thick) and the bezel, at the
  top corners, for a lanyard. Vertical in the print orientation.
- **Logo**: the wordmark is debossed 0.6 mm into the back, which is the face the tub prints on.
  Please keep the lettering crisp (a smooth bed or textured sheet are both fine).
- Other openings: USB-C at the bottom (13.35 x 7.5 mm, rounded ends), a speaker slot in the top wall
  (4.1 x 2.8 mm, rounded ends), and a Ø 1.8 mm pinhole through the back's outer skin into the strap
  tunnel.
- Other overhangs are small: the bead round the bezel (0.4 mm), and the undersides of the two 4 mm
  button pads (they flare at 45 degrees out of the wall).

## Quantities to quote

| Sets (1 tub + 1 bezel) | |
|---|---|
| 2 | prototype |
| 10 | |
| 50 | |

Please include: price per set at each quantity, setup fees, lead time, and shipping.

## Questions welcome

If any feature is too fine for your process (the 0.5 mm slits or the 0.7 mm strips round the
buttons, most likely), please say what you'd change.
