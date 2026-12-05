# Ellie D: notes for AI agents

Ellie D drives a Christmas tree LED strip from a Raspberry Pi. It has been running every
Christmas since 2018. It is a **hand-written personal project**, and the owner must be able
to read, understand and change every line of it without AI help.

## How to work in this repo

- **Small, reviewable changes.** One idea per commit. No sweeping rewrites or drive-by refactors.
- **Explain the non-obvious.** If a change needs explaining, explain it in the commit message or
  in a short comment, not in a long docstring.
- **Plain Python over clever Python.** Prefer simple `for` loops over numpy vectorisation,
  metaclasses, decorators or deep inheritance, unless the Pi 3 genuinely needs the speed.
  If speed is the reason, say so.
- **Ask before structural changes** (new packages, a new runtime, changes to the pixlet contract,
  new dependencies).
- **Don't break old pixlets.** Extend the pixlet contract by adding things, never by changing what's already there.
- Commit only when asked.

## The pixlet contract

A pixlet is one module in `pixlets/` (or `pixlets/audio/`) holding one effect class:

```python
class MyEffect:
    FX_NAME = "My effect"          # shown when the effect starts
    FX_DESC = "What it looks like"

    def __init__(self, led_array):  # numpy uint8 array, shape [led_count, 3], RGB
        self.led_array = led_array

    def render(self, inputs):       # called once per frame; write colours into led_array
        t = inputs["time"]          # seconds since start
```

`inputs` always has `time`, `time_delta` and `frames`. Audio pixlets also get `is_beat` and
`is_onset`. Pixlets must not know about hardware, strip length (use `len(self.led_array)`)
or each other.

Gotchas:
- Animate with `time` / `time_delta`, never per frame. The frame rate differs between the
  Mac and the Pi.
- Keep values within 0–255 and convert to `int` before doing maths on values read back from
  `led_array`. While it is still a numpy `uint8` array, numpy 2 wraps on overflow.
- Write whole LEDs (`led_array[i] = [r, g, b]`). Never change a single channel in place
  (`led_array[i][0] = …`): rows may be shared lists, such as entries from a colour table.
- Only use `math` and `random` (no `random.sample`, which MicroPython lacks).
- Run `python3 check_pixlets.py` after changing a pixlet. It runs every pixlet for 30
  simulated seconds on a plain list and reports crashes and out-of-range colours.

## Style

Match the owner's existing pixlets (`holidays.py`, `twinklefairy.py`, `rainbowchase.py`):
short and direct, short docstrings, British spelling (`colour`), colour tables as module-level
lists of `[r, g, b]` with a trailing comment naming each colour.

## Running

```sh
python3 ellied.py                    # cycle through all pixlets, 5s each
python3 ellied.py --fx aurora        # one pixlet by module name
python3 ellied.py --time 60          # how the Pi runs it (see ellied.service)
```

`ledstrip.py` uses `rpi_ws281x` on the Pi and falls back to the `vrtneopixel` simulator elsewhere.

## Hardware

- Raspberry Pi 3, running `ellied.service` under systemd.
- 150 × WS281x (GRB) on GPIO 18, brightness 64.
- The strip is **snaked** around the tree, not a neat spiral, so LED index does not map
  simply to height or angle.
- A Raspberry Pi Pico (MicroPython) driving a separate, standalone APA102 strip is in
  prototype (not yet in the repo). The goal is for the Pi and the Pico to **share the same
  pixlets**, so both platforms and strip types can be deployed and maintained from one codebase.

## Architecture decisions

- **No numpy in the core or in shared pixlets.** `led_array` is becoming a plain list of
  `[r, g, b]`, and pixlets use only `math` and `random`, so the same code runs under CPython
  (Pi, desktop) and MicroPython (Pico). The strip driver converts values to `int` and clamps
  them to 0–255. numpy is allowed only in Pi-only audio analysis.
- Work in progress on the `pico` branch: a shared loop, a shared loader, `clock.py`, per-device
  `config/`, and drivers in `strips/`. Until that lands, the description above shows the
  old numpy contract.

## Direction

These are the owner's plans. Don't start any of them unasked:
spatial pixlets mapped to the real tree shape, a better tree-shaped simulator, the Pico
target, Home Assistant control, and audio-driven shows (generic and song-specific) played from
the Pi, possibly to a Bluetooth speaker.
