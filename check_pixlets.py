#!/usr/bin/env python3
# Run every pixlet for a while on a plain list, no strip attached, and report problems.
# Written to run under both CPython and MicroPython (unix port).
#
#   python3 check_pixlets.py                 # all pixlets
#   python3 check_pixlets.py pixlets/audio   # another folder

import os
import sys

LED_COUNT = 150
FPS = 40
SECONDS = 30


def pixlet_class(module):
    """The class in the module that has a render method."""
    for value in module.__dict__.values():
        if isinstance(value, type) and hasattr(value, "render"):
            return value
    return None


def check(folder, name):
    module = __import__(folder.replace("/", ".") + "." + name, None, None, ["x"])
    fx_class = pixlet_class(module)
    if fx_class is None:
        return "no class with a render method"

    led_array = [[0, 0, 0] for _ in range(LED_COUNT)]
    fx = fx_class(led_array)
    inputs = {"time": 0, "time_delta": 1 / FPS, "frames": 0, "is_beat": False, "is_onset": False}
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
    names = sorted(f[:-3] for f in os.listdir(folder) if f.endswith(".py") and not f.startswith("_"))
    failed = 0

    for name in names:
        try:
            error = check(folder, name)
        except Exception as e:
            error = "crashed: {}: {}".format(type(e).__name__, e)

        print("{:16} {}".format(name, error or "ok"))
        if error:
            failed += 1

    sys.exit(1 if failed else 0)
