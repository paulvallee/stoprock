# Case

A two-part white TPU case for the CoreInk (white to match it, as some of it shows through): a **tub** (back and walls, with the button pads, strap tunnel,
rocker cut-out, USB-C opening and reset pinhole) and a **bezel** (the front frame, with a faceted cut-gem front) that snaps into a
groove in the tub's rim. Concept sketch: [`docs/mockups/case-concept.png`](../../docs/mockups/case-concept.png).

| File | |
|---|---|
| `case.py` | The model, in code: change a number, run it, get new STLs |
| `stoprock-case-tub.stl`, `stoprock-case-bezel.stl` | Printable parts, oriented for printing |
| `preview.png` | Renders of both parts (made with `render/`) |
| `mount-concept.png` | The same case on a cord lanyard and on a broom (silicone band) |
| `buttons-mockup.png` | The buttons: views, cutaways and sections (made by `render/mockup.py`) |
| `dial-mockup.png` | The rocker window and the dial fill (made by `render/dial.py`) |
| `usb-mockup.png` | The USB-C opening against the CoreInk's ports (made by `render/usb.py`) |
| `button-overlay.png` | Each button pad's outline over the CoreInk's key (made by `render/overlay.py`) |
| `band-section.png` | Section through the tunnel: the band's bonded overlap inside it |
| `QUOTE.md` | What to send a print shop with the STLs |
| `stoprock-case-quote.zip` | STLs + preview + QUOTE.md, ready to attach |

The CoreInk's dimensions and the positions of its buttons, dial, ports and reset come from our own
record, [`../coreink/coreink.json`](../coreink/coreink.json) (readable version:
[`../coreink/DIMENSIONS.md`](../coreink/DIMENSIONS.md)); `case.py` reads it. They were measured from
M5Stack's 3D model of the CoreInk's enclosure (not kept here) and agree with M5Stack's dimension
drawing. Given that model as `render/model-coreink.stl`, the `fit-*` views in `render/` show it in
the case; it sits with no overlap. The first prints are for fit: expect to tune the 0.2 mm fit gap,
the button nubs and the snap bead.

The concept sketch puts the power button on the left; the drawing shows it on the right, below the
dial, and the model follows the drawing.

**Buttons.** Over each of the CoreInk's keys a pad 1 mm inside the outline of the key's flush,
pressable part (not the recessed flexible tongue beside it; measured from M5Stack's model,
`../coreink/`'s top "key" and right "power_key"), standing 4 mm out of the case and reaching 0.3 mm
in, across the 0.2 mm fit gap, onto the key: that is its pusher. Outside, the pad flares at 45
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

**Rocker.** The window in the right wall is centred on the dial wheel's slot (where its rim comes
through the CoreInk's side, 13.0 x 2.8 mm; the rim doesn't stand out of it): its ends and top are
1.5 mm off the slot with a 1.5 mm chamfer round the outside as an even offset, and its bottom is the
CoreInk's own 45-degree slope below the wheel carried on through the wall, so the slope runs on
unbroken from the CoreInk to the outside. The wall above it is
whole up to the front. Round the dial the CoreInk's front-right corner is cut back in a channel
above the wheel; a block on the inside of the right wall fills it, 0.2 mm off the CoreInk, up to the
CoreInk's front, so the case rests on the CoreInk there and the bezel sits on it. Its underside
slopes at 45 degrees: it prints unsupported, and it eases the CoreInk past it as it goes in (the
wall gives about 1.7 mm, for the CoreInk's edge below the wheel). (The first print's window ran to
the front, leaving a thin strip of wall over an empty channel.) `dial-mockup.png` shows it.

**Mount.** One tunnel runs across the back (21 x 2 mm, open at both sides; the TPU stretches for a
3 mm cord). A lanyard cord through it, its ends meeting at a sliding cord-lock bead above the case,
hangs the case upright and centred. On a broom, a silicone band (about 20 x 1 mm) goes through the
tunnel and round the handle, and its ends are overlapped and bonded with a silicone adhesive, the
overlap lying doubled inside the tunnel; the case and band slide on and off over the top of the
handle. The back is flat (it's what the tub prints standing on), with the stoprock wordmark
debossed 0.5 mm below the tunnel. The reset pinhole goes through the back's outer skin into the tunnel only: slide the band or cord
aside to use it. The floor above the tunnel stays whole (a hole there couldn't be printed), and the
TPU flexes enough to press the reset through it. The mount replaced a corner lanyard loop.
