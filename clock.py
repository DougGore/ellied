# Time for the main loop. The only place that knows the difference between
# CPython (Pi, desktop) and MicroPython (Pico).

import time

if hasattr(time, "ticks_ms"):
    # MicroPython: ticks_ms wraps round every few days, so add up the
    # differences between ticks instead of using it directly.
    _last_tick = time.ticks_ms()
    _seconds = 0.0

    def now():
        """Seconds since the clock started."""
        global _last_tick, _seconds
        tick = time.ticks_ms()
        _seconds += time.ticks_diff(tick, _last_tick) / 1000
        _last_tick = tick
        return _seconds
else:
    # CPython: monotonic never jumps, unlike time(), which can when the
    # Pi sets its clock from the internet after booting.
    def now():
        """Seconds since an arbitrary starting point."""
        return time.monotonic()

def sleep(seconds):
    time.sleep(seconds)
