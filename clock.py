# Time for the main loop. The only place that knows the difference between
# CPython (Pi, desktop) and MicroPython (Pico).
#
# Time is counted in whole microseconds. Whole numbers never lose precision,
# whereas the Pico's 32-bit floats would get too coarse for smooth animation
# after a few hours of counting seconds.

import time

if hasattr(time, "ticks_us"):
    # MicroPython: ticks_us wraps round every few minutes, so add up the
    # differences between ticks instead of using it directly.
    _last_tick = time.ticks_us()
    _us = 0

    def now_us():
        """Microseconds since the clock started."""
        global _last_tick, _us
        tick = time.ticks_us()
        _us += time.ticks_diff(tick, _last_tick)
        _last_tick = tick
        return _us

    def sleep_us(us):
        time.sleep_us(us)
else:
    # CPython: monotonic never jumps, unlike time(), which can when the
    # Pi sets its clock from the internet after booting.
    def now_us():
        """Microseconds since an arbitrary starting point."""
        return time.monotonic_ns() // 1000

    def sleep_us(us):
        time.sleep(us / 1000000)
