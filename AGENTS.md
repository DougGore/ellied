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

    def __init__(self, led_array):  # plain list of [r, g, b], one per LED
        self.led_array = led_array

    def render(self, inputs):       # called once per frame; write colours into led_array
        t = inputs["time"]          # seconds since this pixlet started
```

`inputs` always has `time`, `time_delta`, `frames` and `positions`. `time` and `frames` count from when the
current pixlet started, so `time` stays small enough for the Pico's 32-bit floats. The clock
underneath counts whole microseconds. Running one pixlet forever with `--fx` lets `time` grow,
and on the Pico motion gets coarse after about a day. Audio pixlets also get `is_beat` and
`is_onset`.

`positions` is where each LED is: one `(x, y)` per LED, from 0 to 1, with `(0, 0)` at the bottom
left and the same scale on both axes (see `layout.py`). On the tree it comes from the camera map in
`config/tree_map.py`. Devices without a map get a straight line up the middle, so spatial pixlets
run everywhere. Read it; don't change it.

Pixlets must not know about hardware, strip length (use `len(self.led_array)`) or each other.

Gotchas:
- Animate with `time` / `time_delta`, never per frame. The frame rate is set per device in
  `config/` and differs between the Pi, the Pico and the Mac. If an effect used to depend on
  frames (rocket, fallingsnow, festivefire), its rates are calibrated to the frame rate measured
  on the tree, so it looks the same. Keep that calibration when changing them.
- Aim for whole numbers within 0–255. The strip driver clamps and rounds anyway, so a stray
  float or overshoot won't crash, but `check_pixlets.py` will flag it.
- Write whole LEDs (`led_array[i] = [r, g, b]`). Never change a single channel in place
  (`led_array[i][0] = …`): rows may be shared lists, such as entries from a colour table.
- Only use `math` and `random` (no `random.sample`, which MicroPython lacks).
- Run `python3 check_pixlets.py` and `micropython check_pixlets.py` after changing a pixlet.
  It runs every pixlet for 30 simulated seconds on a plain list and reports crashes and
  out-of-range colours. (The Mac's MicroPython has full-precision floats; the Pico's are
  32-bit, so keep maths on large numbers out of pixlets.)

## Style

Match the owner's existing pixlets (`holidays.py`, `twinklefairy.py`, `rainbowchase.py`):
short and direct, short docstrings, British spelling (`colour`), colour tables as module-level
lists of `[r, g, b]` with a trailing comment naming each colour.

## Running

```sh
python3 ellied.py                    # cycle through all pixlets, 5s each
python3 ellied.py --fx aurora        # one pixlet by module name
python3 ellied.py --time 60          # how the Pi runs it (see ellied.service)
python3 ellied.py --config tree      # device settings from config/ (tree is the default)
python3 check_pixlets.py             # test every pixlet, no strip needed
micropython check_pixlets.py         # ... and under MicroPython (brew install micropython)
./deploy_pico.sh                     # copy to a Pico over USB with mpremote, see pico/README.md
```

How it fits together:
- `ellied.py`: `run(config, …)` is the main loop, with a fixed frame rate (`config.FPS`). It
  prints each effect's average fps when the effect ends.
- `clock.py`: the only code that differs between CPython and MicroPython time. It counts
  whole microseconds (`now_us()`, `sleep_us()`).
- `pixlet_manager.py`: finds pixlets with `os.listdir` and imports each one when it comes up.
- `config/<device>.py`: plain Python settings per device. `tree.py` is the Pi, `pico.py` is the
  Pico. `STRIP` names the driver, alongside `LED_COUNT`, `FPS`, `BRIGHTNESS` and pins.
- `strips/<name>.py`: one driver per strip type, each a `LedStrip(config)` with
  `display(led_array)` that clamps to 0–255. `ws281x` is the tree (rpi_ws281x, needs root),
  `apa102` is the Pico (SPI, with SK9822 support), and `simulator` is the desktop. If the
  configured driver can't load (e.g. on the Mac), `ellied.py` falls back to the simulator.
- `pico/main.py` runs `ellied.run(config.pico)` at power-up. `pico/README.md` covers wiring
  and deploying.
- `control.py`: Home Assistant control over MQTT, for devices whose config has `MQTT_HOST`
  (the tree). It runs in a background thread and only sets values (`on`, `brightness`,
  `fx_name`, `fx_time`, `power_off_requested`) that the main loop reads each frame. Home
  Assistant discovers a light (on/off, brightness, effect = "Cycle" or a pixlet's `FX_NAME`), a
  "Seconds per effect" number, Show and Power sensors, and a "Prepare for power off" button.
  Brightness (the full 0–255 range) and seconds per effect are saved to `config/saved.json`
  (git-ignored) and restored at start-up.
  Power reads Running, Shutting down, Safe to switch off, or Offline. "Safe" uses an MQTT last
  will that is swapped in just before `systemctl poweroff`. It is sent when the shutdown
  stops Ellie D, which is ordered to happen just before the network goes down. That is late in
  the shutdown but **not the very end**: automations that cut power should wait about 15s more. The MQTT login lives in `config/secrets.py` (git-ignored; see
  `config/secrets_example.py`). Needs `python3-paho-mqtt` on the Pi.
- `layout.py` gives pixlets their `positions`. `tools/map_tree.py` (desktop only, needs OpenCV
  in `tools/venv`, see `tools/README.md`) makes `config/tree_map.py` with a camera, lighting
  LEDs one at a time through `tools/light_leds.py` on the Pi.
- `mellied*.py` are unfinished audio experiments (Pi only, need numpy, aubio, pyaudio).

## Hardware

- Raspberry Pi 3, running `ellied.service` under systemd (alias `xmaslights`). The committed
  file is a template with no paths or usernames: install it with `./install_service.sh`
  from the checkout on the Pi. Deploy with `git pull` and `sudo systemctl restart ellied`.
- 150 × WS281x (GRB) on GPIO 18. Starts at brightness 128 (full is eye-watering up close).
- The strip is **snaked** around the tree, not a neat spiral, so LED index does not map
  simply to height or angle.
- An original Raspberry Pi Pico (RP2040, MicroPython) drives a separate, standalone APA102 strip. It **shares
  the same loop and pixlets** as the tree, so both platforms and strip types are deployed and
  maintained from one codebase. The prototype was unstable, probably wiring, power or signal
  levels (see `pico/README.md`). The original is preserved in commit `3d1073a`.

## Architecture decisions

- **No numpy in the core or in shared pixlets.** `led_array` is a plain list of
  `[r, g, b]`, and pixlets use only `math` and `random`, so the same code runs under CPython
  (Pi, desktop) and MicroPython (Pico). The strip driver converts values to `int` and clamps
  them to 0–255. numpy is allowed only in Pi-only audio analysis.
- **A fixed frame rate (100 fps on the tree).** On the Pi 3 the strip tops out at about 160 fps.
  Before the frame rate was fixed, the busier effects ran at about 107 fps, so 100 keeps motion
  as smooth and leaves CPU free.

## Direction

These are the owner's plans. Don't start any of them unasked:
spatial pixlets mapped to the real tree shape, a better tree-shaped simulator, the Pico
target, and audio-driven shows (generic and song-specific) played from
the Pi, possibly to a Bluetooth speaker.
