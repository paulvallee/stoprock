# Request for quote: stoprock case (2 TPU parts)

A protective case for a small handheld timer (an M5Stack CoreInk, 40 x 56 x 16 mm). Two parts that
snap together around the device. **Prototype**: the first order is for fit testing, and the design
will likely change once printed.

## Files

| File | Part | Size (mm, as oriented in the file) | Volume | Approx. weight (TPU) |
|---|---|---|---|---|
| `stoprock-case-tub.stl` | Tub: back and walls, two buttons, strap tunnel, logo on the back | 50.0 x 66.0 x 23.0 | 17.1 cm³ | 21 g |
| `stoprock-case-bezel.stl` | Bezel: front frame round the screen, faceted front | 43.3 x 59.3 x 5.1 | 5.1 cm³ | 6 g |

Units are millimetres. Both files are already oriented for printing, each standing on its flat back
(the bezel's faceted front facing up). `preview.png` shows both parts and how they fit; `button-section.png` shows the buttons in section.

## Material and finish

- **TPU, Shore 95A** (FDM), **white**, to match the white device it holds. If you also print TPU by
  SLS (naturally white, about 88-90A), please quote that too, and say which you'd recommend for the
  features below. (MJF TPU usually comes grey or dyed black, so it doesn't suit the colour.)
- Solid parts: **100% infill** (or enough perimeters that the thin features are solid).
- Layer height 0.2 mm or finer. Standard as-printed finish; no painting.
- Tolerance ±0.2 mm or better where possible.

## Features to be aware of

- **Buttons** (top, and right side): each is a plunger standing 5 mm out of the wall, held only by
  a **0.6 mm skirt** in the middle of the wall: a **2.5 mm groove** cut from the outside and one cut
  from the inside leave just the skirt. The grooves need to come out clean (not fused), and please
  **don't put support in them**: tearing it out would tear the skirt. Nothing there should need it:
  each plunger has a 45-degree V underneath in the print orientation, and the groove roofs overhang
  less than 1 mm. A 0.3 mm bump on each plunger's inside face needs to stay crisp.
- **Faceted front**: the bezel's front is made of flat triangular planes at different angles (a
  cut-gem look). The facets are part of the design: please keep their edges crisp.
- **Snap fit**: the bezel has a 0.35 mm bead round its edge that clicks into a 0.4 mm groove inside
  the tub's rim.
- **Strap tunnel**: a 21 x 2 mm tunnel runs across the back, open at both sides, for a lanyard or a
  strap round a broom handle. In the print orientation its roof is a 21 mm bridge: please support
  it if your process needs to, and leave the tunnel clear. It will be pulled on, so the back should
  be fully solid.
- **Logo**: the wordmark is debossed 0.5 mm into the back, which is the face the tub prints on.
  Please keep the lettering crisp (a smooth bed or textured sheet are both fine).
- Openings: a cut-out on the right side (19.5 x 11.5 mm, with a 1.2 mm chamfer round its outer edge), USB-C opening at the bottom (12.5 x 10 mm), and a
  1.8 mm pinhole through the back (it crosses the strap tunnel).
- Other overhangs are small (rims, up to 1.5 mm).

## Quantities to quote

| Sets (1 tub + 1 bezel) | |
|---|---|
| 2 | prototype |
| 10 | |
| 50 | |

Please include: price per set at each quantity, setup fees, lead time, and shipping.

## Questions welcome

If any feature is too fine for your process (the 0.6 mm skirts or the grooves round the plungers,
most likely), please say what you'd change.
