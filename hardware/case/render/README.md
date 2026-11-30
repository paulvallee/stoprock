# Case renders

`index.html` draws the two STL files with three.js; `shoot.js` screenshots each view with
Playwright's Chromium. From this folder:

```sh
npm install three@0.170.0 playwright
python3 ../case.py                 # also writes model-*.stl here, in model coordinates
python3 from_print.py              # or instead: model-tub.stl and model-bezel.stl from the printable STLs as they are
python3 -m http.server 8377 &      # the page loads its modules and the STLs over http
node shoot.js                      # -> view-*.png (front, bezel, right, exploded, tub, mount, cord, cord-close, broom, broom-side)
python3 section.py                 # -> ../band-section.png
python3 sheets.py                  # -> ../preview.png, ../mount-concept.png
python3 overlay.py                 # -> ../button-overlay.png (needs model-coreink.stl, M5Stack's enclosure model)
python3 mockup.py cuts             # cutaway parts; then node shoot.js btn-top btn-side buttons-in cut-top cut-power
python3 mockup.py sheet            # -> ../buttons-mockup.png
python3 usb.py                     # -> ../usb-mockup.png (needs model-coreink.stl)
python3 dial.py                    # -> ../dial-mockup.png (needs model-coreink.stl; after node shoot.js rocker dial-front)
python3 sideview.py                # -> ../rocker-side-view.png (after node shoot.js side-face)
python3 topview.py                 # -> ../rocker-top-view.png (after node shoot.js top-face)
python3 fullviews.py               # -> ../assembled-views.png (after node shoot.js full-top full-top-x full-side full-side-x)
python3 speaker.py                 # -> ../speaker-mockup.png (after node shoot.js speaker-top speaker-tilt)
python3 backview.py                # -> ../back-view.png (after node shoot.js full-back-tilt)
```

`hardware/case/preview.png` is those five views side by side, with captions.
