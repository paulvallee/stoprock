# Case renders

`index.html` draws the two STL files with three.js; `shoot.js` screenshots each view with
Playwright's Chromium. From this folder:

```sh
npm install three@0.170.0 playwright
python3 ../case.py                 # also writes model-*.stl here, in model coordinates
python3 -m http.server 8377 &      # the page loads its modules and the STLs over http
node shoot.js                      # -> view-*.png (front, bezel, right, exploded, tub, mount, cord, cord-close, broom, broom-side)
python3 section.py                 # -> ../band-section.png
python3 buttons.py [strip]         # -> ../button-section[-strip].png (needs model-coreink.stl, M5Stack's enclosure model)
TUB=strip node shoot.js btn-top    # the views with the strip-style tub (python3 ../case.py strip first)
python3 mockup.py cuts             # the strip style's cutaway parts; then node shoot.js cut-top cut-power
python3 sound.py parts             # the sound vent's parts (case.SOUND_VENT on); then TUB=sound node shoot.js vent, node shoot.js cut-sound
python3 sound.py sheet             # -> ../sound-vent-mockup.png (the floor vent, superseded by the vent slit)
python3 topvent.py                 # -> ../top-vent-mockup.png (after TUB=strip node shoot.js top-down-close)
python3 mockup.py sheet            # -> ../pyramid-mockup.png (after TUB=strip node shoot.js front btn-top btn-side buttons-in)
python3 sheets.py                  # -> ../preview.png, ../mount-concept.png
```

`hardware/case/preview.png` is those five views side by side, with captions.
