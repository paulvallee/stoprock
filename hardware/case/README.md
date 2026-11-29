# Case

A two-part white TPU case for the CoreInk (white to match it, as some of it shows through): a **tub** (back and walls, with the two buttons, strap tunnel,
rocker cut-out, USB-C opening and reset pinhole) and a **bezel** (the front frame, with a faceted cut-gem front) that snaps into a
groove in the tub's rim. Concept sketch: [`docs/mockups/case-concept.png`](../../docs/mockups/case-concept.png).

| File | |
|---|---|
| `case.py` | The model, in code: change a number, run it, get new STLs |
| `stoprock-case-tub.stl`, `stoprock-case-bezel.stl` | Printable parts, oriented for printing |
| `preview.png` | Renders of both parts (made with `render/`) |
| `mount-concept.png` | The same case on a cord lanyard and on a broom (silicone band) |
| `button-section.png` | Sections through the two buttons, over the CoreInk's keys |
| `stoprock-case-tub-strip.stl`, `button-section-strip.png`, `pyramid-mockup.png` | The tub with the strip-style (pyramid) buttons, an option: its sections and a mock-up |
| `band-section.png` | Section through the tunnel: the band's bonded overlap inside it |
| `QUOTE.md` | What to send a print shop with the STLs |
| `stoprock-case-quote.zip` | STLs + preview + button sections + QUOTE.md, ready to attach |

The CoreInk's dimensions and the positions of its buttons, dial, ports and reset come from our own
record, [`../coreink/coreink.json`](../coreink/coreink.json) (readable version:
[`../coreink/DIMENSIONS.md`](../coreink/DIMENSIONS.md)); `case.py` reads it. They were measured from
M5Stack's 3D model of the CoreInk's enclosure (not kept here) and agree with M5Stack's dimension
drawing. Given that model as `render/model-coreink.stl`, the `fit-*` views in `render/` show it in
the case; it sits with no overlap. The first prints are for fit: expect to tune the 0.2 mm fit gap,
the buttons' skirts and bumps, and the snap bead.

The concept sketch puts the power button on the left; the drawing shows it on the right, below the
dial, and the model follows the drawing.

**Buttons.** Over each of the CoreInk's two keys (top, and the power key on the right) a plunger runs
through the wall and stands 5 mm out of it. A groove cut from the outside and one cut from the inside
leave only a thin skirt (0.6 mm thick, 2.5 mm wide, in the middle of the wall) holding it, so it
moves freely. On its inside face a 0.3 mm bump in the shape of the key's pressable part (the flush
part, not the recessed flexible tongue next to it; see `../coreink/DIMENSIONS.md`) reaches across
the 0.2 mm fit gap onto the key; it is 0.2 mm inside the key's outline so the fit play can't move it
off. The tub prints on its back, so the plungers stick out sideways: each has a 45-degree V
underneath (pointing to the back) and the groove roofs are under 1 mm, so nothing near a skirt needs
support. `button-section.png` shows both. The first version's pads were centred on the whole
button opening, which put the side pad about 2 mm off the power key.

**Buttons, strip option** (`python case.py strip` -> `stoprock-case-tub-strip.stl`;
`button-section-strip.png`, `pyramid-mockup.png`). As phone cases do it: no skirt all round, just two
slits, one above and one below each key and about as long as it, so the button sits on a key-sized
strip of the wall (the key plus 1 mm along the wall, 0.5 mm across) held at both ends, bending like
a little beam. The slits run along the print layers, so the strip bends along its printed lines,
never across them (the skirt can't manage that for both buttons, as they are on walls at right
angles). They go through the wall at 45 degrees, closing towards the outside (hairlines you can't
see through, a 45-degree roof to print, and pressing opens them), and their ends are rounded so a
tear can't start there. A pocket from the inside thins the strip to 0.7 mm. A strip this short only
bends if what is fixed to it is narrow, so both sides meet it through a 1.6 mm stem, filleted where
it joins: outside, a pyramid standing 0.5 mm off the wall (enough for the key's travel, too little
for grit or a strap), wide enough at its base to hide the slits' ends and the top slit, tapering
over 5 mm to a 4 mm face over the key, its back edge chamfered so a glove or strap slides over it;
inside, a pyramid widening from the stem to the key's own shape, 0.3 mm proud of the wall. Its
underside is a 45-degree keel (it prints on its back), so nothing needs support. Rough press force
at 0.3 mm: about 1.5 N on top, about 3 N on the side (its key is smaller). Not yet the default:
`BUTTON_STYLE` in `case.py`.

**Sound.** The CoreInk's two little notches in its top face, beside the top key, are most likely its
buzzer's sound port (to confirm by covering them while it beeps), and the case's top wall would
seal them. In the strip style (`SOUND_SLIT`) they get a slit of their own in line with the top
button's bottom slit, with a 1 mm bridge between so the button's strip stays held at both ends:
from outside, one slit with a break. A shallow pocket inside joins the notches to it.
`top-vent-mockup.png` shows it. (An earlier idea, a pocket under the grille on the CoreInk's back
leading to slots in the left wall, is `SOUND_VENT`, off: `sound-vent-mockup.png`.)

**Mount.** One tunnel runs across the back (21 x 2 mm, open at both sides; the TPU stretches for a
3 mm cord). A lanyard cord through it, its ends meeting at a sliding cord-lock bead above the case,
hangs the case upright and centred. On a broom, a silicone band (about 20 x 1 mm) goes through the
tunnel and round the handle, and its ends are overlapped and bonded with a silicone adhesive, the
overlap lying doubled inside the tunnel; the case and band slide on and off over the top of the
handle. The back is flat (it's what the tub prints standing on), with the stoprock wordmark
debossed 0.5 mm below the tunnel. The reset pinhole goes through the back and the tunnel: slide the
band or cord aside to use it. The mount replaced a corner lanyard loop.
