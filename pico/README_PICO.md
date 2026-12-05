APA102 (DotStar) on Raspberry Pi Pico

Wiring
- Connect Pico GND to LED strip GND.
- Connect Pico 3.3V (or appropriate power) to LED strip VCC.
- Connect Pico SCK (GPIO 18) to strip CLK.
- Connect Pico MOSI (GPIO 19) to strip DATA.
- If using level shifting or separate power supply, ensure common ground.

Notes
- `apa102_ledstrip.py` provides a small APA102 driver and a `LedStrip` wrapper with a `display(led_array)` method.
- `ellied.py` will prefer the `apa102_ledstrip` wrapper if present. On a desktop, it falls back to original `ledstrip` implementation.

Running on Pico
1. Copy the project files to the Pico filesystem (e.g., using Thonny or rshell).
2. Run `ellied.py` from the REPL or set as main script. Make sure you have MicroPython firmware installed.

Testing
- Use `blink.py` on the Pico to test a simple rainbow chase (already provided).
- After that, run `ellied.py` on the Pico to run pixlets. Note: some effects use `numpy` features and will run slower or may require adaptation; these are implemented to work with list-based `led_array` where possible.

Limitations
- `numpy`-based pixlets will not run under MicroPython; they'll use list operations instead. Some math functions (sin, cos) used in pixlets rely on `math` or `utime`.
- Timing and performance depend on Pico CPU and strip length. Adjust `NUM_LEDS` in `ellied.py`.

If something fails on the Pico, provide the traceback and I'll adjust the port further.
