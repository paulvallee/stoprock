# Case

A two-part white TPU case for the CoreInk (white to match it, as some of it shows through): a **tub** (back and walls, with the button pads, strap tunnel,
rocker cut-out, USB-C opening and reset pinhole) and a **bezel** (the front frame, with a faceted cut-gem front) that is glued into a
groove in the tub's rim, its edge flush with the rim. Concept sketch: [`docs/mockups/case-concept.png`](../../docs/mockups/case-concept.png).

| File | |
|---|---|
| `case.py` | The model, in code: change a number, run it, get new STLs |
| `stoprock-case-tub.stl`, `stoprock-case-bezel.stl` | Printable parts, oriented for printing: tub v18 and bezel v9 (edited outside `case.py`: flush seam with a triangular glue bead (see `flush_seam.py`), slit-free `0.90 mm` button membranes with 45° interior pusher ramps, open-top USB-C & rocker bridge tabs, dual `1.0 × 1.8 mm` speaker ports, beveled screen opening, 4 corner cord holes, flush strap tunnel, and clean flat back wordmark; running `case.py` overwrites them with its own) |
| `flush_seam.py` | Made tub v18 and bezel v9 from v15 and v6 by editing their STLs: the joint is a right triangle in section, its flat base continuing the ledge (the bezel's floor), its 45° slope back up to the wall. Groove 0.72 mm (0.53 mm of wall behind it), bead 0.6 mm, a 0.12 mm glue line; above it, from 19.22 mm to the rim's top, the bezel's sides meet the rim's inner wall with no gap |
| `preview.png` | Renders of both parts (made with `render/`) |
| `mount-concept.png` | The same case on a cord lanyard and on a broom (silicone band) |
| `buttons-mockup.png` | The buttons: views, cutaways and sections (made by `render/mockup.py`) |
| `dial-mockup.png` | The rocker window and the dial fill (made by `render/dial.py`) |
| `usb-mockup.png` | The USB-C opening against the CoreInk's ports (made by `render/usb.py`) |
| `button-overlay.png` | Each button pad's outline over the CoreInk's key (made by `render/overlay.py`) |
| `holes.png` | The cord holes (front and back) and the strap tunnel's exit beside the rocker window |
| `seam.png` | Section through the joint, before (v15/v6) and after (v18/v9) the flush seam |
| `band-section.png` | Section through the tunnel: the band's bonded overlap inside it |
| `QUOTE.md` | What to send a print shop with the STLs |
| `stoprock-case-quote.zip` | STLs + preview + QUOTE.md, ready to attach |

The CoreInk's dimensions and the positions of its buttons, dial, ports and reset come from our own
record, [`../coreink/coreink.json`](../coreink/coreink.json) (readable version:
[`../coreink/DIMENSIONS.md`](../coreink/DIMENSIONS.md)); `case.py` reads it. They were measured from
M5Stack's 3D model of the CoreInk's enclosure (not kept here) and agree with M5Stack's dimension
drawing. Given that model as `render/model-coreink.stl`, the `fit-*` views in `render/` show it in
the case; it sits with no overlap. The CoreInk is widest mid-depth: its sides lean in 0.2 mm towards
each face, and its corners are R 4.1 there. The pocket follows that shape 0.05 mm off it at every
depth (it was a straight 0.2 mm gap with R 3.2 corners, which left 0.4 mm at the faces and 0.75 mm at
the corners). Its mouth is 0.15 mm a side narrower than the device's middle: the TPU stretches over
it. Expect to tune the fit gap (`FIT`) and the buttons' reach from the first print.

The concept sketch puts the power button on the left; the drawing shows it on the right, below the
dial, and the model follows the drawing.

**Buttons.** Over each of the CoreInk's keys a pad 1 mm inside the outline of the key's flush,
pressable part (not the recessed flexible tongue beside it; measured from M5Stack's model,
`../coreink/`'s top "key" and right "power_key"), standing 4 mm out of the case and reaching across
the fit gap to 0.1 mm past the device's outline, onto the key: that is its pusher. Outside, the pad flares at 45
degrees by 2 mm all round over its first 2 mm, so its face is 1 mm bigger than the key all round
while its foot on the strip, which sets how freely the strip bends, stays pusher-sized; the flare
prints unsupported and hides most of the slits. `button-overlay.png` shows the keys. Each pad floats on
a strip of the wall freed by two slits, one above it and one below, as phone cases do it: held at
both ends, the strip bends like a little beam. The slits run along the print layers (the tub prints
on its back), so the strip bends along its printed lines, never across them; they run 2.5 mm past
the pad at each end, which is what lets it bend. They go through the wall at 45 degrees, closing
towards the outside: hairlines you can't see through, a 45-degree roof to print, and pressing opens
them; their ends are rounded so a tear can't start there. A pocket from the inside thins the strip
to 0.7 mm. Rough press force at 0.3 mm: about 1.3 N on top, 1 N on the side. `buttons-mockup.png`
shows them. (The first print's pads were centred on the whole button opening, the side one about
2 mm off its key, on a web round the pad; the side one had a ring round it.)

**USB-C.** The opening in the bottom is centred on the USB-C receptacle only, so the case covers
the Grove port behind it (all but a 2 mm strip of its opening, just under the plug), and it is as
big as the USB-C spec lets a plug's moulded grip be, 12.35 x 6.5 mm, plus 0.5 mm all round: the
grip goes through the case's wall right up to the CoreInk, so the plug goes all the way in. (The
first print's opening was centred on both ports, and stopped a plug's grip at its top.)
`usb-mockup.png` shows it.

**Rocker.** Round the dial wheel the opening in the right wall copies the CoreInk's own section:
below the wheel its shell steps in and then slopes down and out at 45 degrees, and the tub's wall
carries that slope straight on to the outside; above the wheel the same section is mirrored, straight
out to the case's outside. At the ends the CoreInk's shell flares out along the dial (1.56 mm along
it per mm outwards), and the opening carries that on too: every side of it continues the CoreInk's
own angle, vertically and horizontally. The window's top corners are rounded only within the bezel,
so the whole curve is the bezel's and the tub's part of each end runs straight up to it. Because the wheel sits nearer the front, the mirrored top reaches almost to
the front edge, where the tub's rim would be a thin flap; so along the dial the bezel takes over: the
tub's rim is cut away and the bezel reaches out to the case's outer face, its underside the mirrored
45-degree slope (it prints lying on its back, so the slope builds up from the plate unsupported).
Above the wheel, the CoreInk's own channel wall forms the mirrored step, under the bezel. The bezel
is glued in (the snap doesn't hold), so it now fills the tub's rabbet, groove and the tab's seams
with no gaps. `dial-mockup.png` shows it.

**Speaker.** The CoreInk's buzzer most likely sounds through two small notches in its top face,
beside the top key (to confirm by covering them while it beeps), which the top wall would seal. One
rounded slot goes straight up through the top wall over them, 0.5 mm clear of them, but stopping
0.8 mm short of the top button's slit so the button's strip stays whole. `speaker-mockup.png` shows it.

**Mount.** One tunnel runs across the back, centred on the rocker window's height (21 x 2 mm, open at both sides; the TPU stretches for a
3 mm cord). A lanyard cord through it, its ends meeting at a sliding cord-lock bead above the case,
hangs the case upright and centred. On a broom, a silicone band (about 20 x 1 mm) goes through the
tunnel and round the handle, and its ends are overlapped and bonded with a silicone adhesive, the
overlap lying doubled inside the tunnel; the case and band slide on and off over the top of the
handle. The back is flat (it's what the tub prints standing on), with the stoprock wordmark
debossed 0.6 mm (leaving 0.8 mm over the strap tunnel) along its diagonal, 55 mm long, reading from top left down to bottom right as seen
from behind, the diagonal away from the reset pinhole (`back-view.png`). The reset pinhole goes through the back's outer skin into the tunnel only: slide the band or cord
aside to use it. The floor above the tunnel stays whole (a hole there couldn't be printed), and the
TPU flexes enough to press the reset through it. The mount replaced a corner lanyard loop.

**Cord holes.** For simply dangling it, a Ø 4.85 hole goes front to back through the lid and the
back at each top corner, in line with the CoreInk's own corner holes: a cord goes through case and
device and girth-hitches round one corner, or through both to hang it level (`holes.png`). The
bottom corners have none (they would hang it upside down). To clear the top right hole by 1 mm the
wordmark is 55 mm long (was 58), its lower end where it was. The tunnel sits centred on the rocker
window (y 38.4), well clear of the holes.
