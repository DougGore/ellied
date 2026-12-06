#!/usr/bin/env python3
# Run every pixlet for a while on a plain list, no strip attached, and report problems.
# Written to run under both CPython and MicroPython (unix port).
#
#   python3 check_pixlets.py                 # all pixlets
#   python3 check_pixlets.py pixlets/audio   # another folder

import sys
from pixlet_manager import PixletManager
from layout import straight_line

LED_COUNT = 150
FPS = 100
SECONDS = 30


def check(pixlet_manager, name):
    fx_class = pixlet_manager.get_pixlet(name)
    if fx_class is None:
        return "no class with a render method"

    led_array = [[0, 0, 0] for _ in range(LED_COUNT)]
    fx = fx_class(led_array)
    inputs = {"time": 0, "time_delta": 1 / FPS, "frames": 0, "is_beat": False, "is_onset": False,
              "positions": straight_line(LED_COUNT)}
    problems = []

    for frame in range(FPS * SECONDS):
        inputs["time"] = frame / FPS
        inputs["frames"] = frame
        inputs["is_beat"] = frame % 20 == 0
        inputs["is_onset"] = frame % 7 == 0
        fx.render(inputs)

        if len(led_array) != LED_COUNT:
            return "led_array length changed to {}".format(len(led_array))

        for i, led in enumerate(led_array):
            if len(led) != 3 or not all(0 <= c <= 255 for c in led):
                problems.append("frame {} led {}: {}".format(frame, i, list(led)))

    if problems:
        return "{} bad values, first: {}".format(len(problems), problems[0])
    return None


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "pixlets"
    pixlet_manager = PixletManager(folder)
    failed = 0

    for name in pixlet_manager.names:
        try:
            error = check(pixlet_manager, name)
        except Exception as e:
            error = "crashed: {}: {}".format(type(e).__name__, e)

        print("{:16} {}".format(name, error or "ok"))
        if error:
            failed += 1

    sys.exit(1 if failed else 0)
