# Tools

Desktop helpers. Not part of Ellie D itself, and never needed on the Pi or the Pico
(except `light_leds.py`, which `map_tree.py` runs on the Pi for you).

## Mapping the tree

`map_tree.py` finds where each LED is on the tree, so pixlets can draw by position
(`inputs["positions"]`, see `layout.py`). It needs OpenCV, kept in its own environment:

```sh
python3 -m venv tools/venv
tools/venv/bin/pip install opencv-python
```

1. Pull the latest code on the Pi, so it has `tools/light_leds.py`.
2. Point a camera at the tree, a few metres back, with the whole tree in view. An iPhone
   works as a Mac camera (Continuity Camera). Darken the room and turn off any other lights
   on the tree.
3. Line it up: `tools/venv/bin/python tools/map_tree.py --preview` shows a live view. Press `n`
   to try the next camera, `q` to quit. It prints the camera number to use.
4. Map: `tools/venv/bin/python tools/map_tree.py --camera N --host you@xmaslights.local`.
   It pauses Ellie D, lights each LED in turn (about two minutes), and starts Ellie D again.
   The first time, macOS asks to let the terminal use the camera. Every photo is kept in
   `tools/map_photos/`, so `--again` remakes the map from them without the tree, e.g. after
   changing `MIN_BRIGHTER` (LEDs fainter than that are taken to be glow, not the LED itself).
5. Check `tools/tree_map_area.jpg` (only the tree should show: that's where it looked) and
   `tools/tree_map_check.jpg`: every LED is circled and numbered, green where the
   camera saw it, red where it was guessed from its neighbours. Then commit
   `config/tree_map.py` and pull it on the Pi.
