# Ripples Pixlet
#
# Rings of colour spreading out from random points on the real tree
# (inputs["positions"]), like stones dropped in a pond, fading as they grow.

from math import sqrt
from random import random, choice

RIPPLES_PER_SECOND = 0.8
SPEED = 0.3         # how fast a ring grows, tree heights per second
RING = 0.1          # how thick a ring is
LIFE = 3            # seconds before a ring has faded away

colours = [
    [255,   0,   0],    # Red
    [  0, 200,   0],    # Green
    [255, 150,   0],    # Gold
    [  0,  80, 255],    # Blue
    [255, 255, 255]     # White
]


class Ripples:
    FX_NAME = "Ripples"
    FX_DESC = "Rings of colour spreading over the tree like ripples on a pond"

    def __init__(self, led_array):
        self.led_array = led_array
        self.ripples = []

    def render(self, inputs):
        positions = inputs["positions"]
        dt = inputs["time_delta"]

        # Start one straight away, then at random
        if not self.ripples or random() < RIPPLES_PER_SECOND * dt:
            x, y = choice(positions)    # from a real LED, so it starts on the tree
            self.ripples.append({'x': x, 'y': y, 'age': 0, 'colour': choice(colours)})

        for ripple in self.ripples:
            ripple['age'] += dt
        self.ripples = [r for r in self.ripples if r['age'] < LIFE]

        for i, (x, y) in enumerate(positions):
            led = [0, 0, 0]
            for ripple in self.ripples:
                distance = sqrt((x - ripple['x']) ** 2 + (y - ripple['y']) ** 2)
                level = 1 - abs(distance - ripple['age'] * SPEED) / RING
                if level > 0:
                    level *= 1 - ripple['age'] / LIFE     # fade as it grows
                    # Where rings cross, the brighter one shows
                    led = [max(l, int(c * level)) for l, c in zip(led, ripple['colour'])]
            self.led_array[i] = led
