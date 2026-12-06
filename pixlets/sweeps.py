# Sweeps Pixlet
#
# Bands of colour sweeping over the tree by where each LED really is
# (inputs["positions"]): up, down, across, out from the middle and round.

import math

SWEEP_SECONDS = 3   # time for one sweep
TAIL = 0.3          # the fading tail behind the band, as a share of the sweep
EDGE = 0.04         # a soft leading edge, so the band doesn't just switch on

MIDDLE = (0.5, 0.5)

colours = [
    [255,   0,   0],    # Red
    [  0, 255,   0],    # Green
    [255, 160,   0],    # Gold
    [  0,  80, 255],    # Blue
    [255,   0, 120],    # Pink
    [255, 255, 255]     # White
]

sweeps = ["up", "down", "left to right", "right to left", "out from the middle", "round"]


def distance_along(sweep, x, y):
    """How far along this sweep the LED at (x, y) is, from 0 to 1."""
    if sweep == "up":
        return y
    if sweep == "down":
        return 1 - y
    if sweep == "left to right":
        return x
    if sweep == "right to left":
        return 1 - x
    if sweep == "out from the middle":
        return math.sqrt((x - MIDDLE[0]) ** 2 + (y - MIDDLE[1]) ** 2) / 0.6
    # round: clockwise from twelve o'clock, like a clock hand
    return (math.atan2(x - MIDDLE[0], y - MIDDLE[1]) / (2 * math.pi)) % 1


class Sweeps:
    FX_NAME = "Sweeps"
    FX_DESC = "Bands of colour sweeping up, down, across and round the tree"

    def __init__(self, led_array):
        self.led_array = led_array

    def render(self, inputs):
        t = inputs["time"]
        number = int(t / SWEEP_SECONDS)
        sweep = sweeps[number % len(sweeps)]
        colour = colours[number % len(colours)]

        # The front of the band, moving from just before 0 to past 1 + TAIL so
        # the tail clears the tree too. Round goes once round instead.
        progress = (t % SWEEP_SECONDS) / SWEEP_SECONDS
        if sweep == "round":
            front = progress
        else:
            front = -EDGE + progress * (1 + TAIL + 2 * EDGE)

        # Stretch the sweep to just cover the tree, whatever its shape
        distances = [distance_along(sweep, x, y) for x, y in inputs["positions"]]
        if sweep != "round":
            low = min(distances)
            span = max(max(distances) - low, 0.001)
            distances = [(d - low) / span for d in distances]

        for i, distance in enumerate(distances):
            behind = front - distance
            if sweep == "round" and behind < 0:
                behind += 1     # the tail carries on past twelve o'clock

            if 0 <= behind < TAIL:
                level = 1 - behind / TAIL
            elif -EDGE < behind < 0:
                level = 1 + behind / EDGE
            else:
                level = 0

            self.led_array[i] = [int(c * level) for c in colour]
