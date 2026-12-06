from math import sin
from random import random

# The whole tree glows like firelight: a warm amber whose brightness
# flickers, golden at its brightest and deep orange as it dims.
STEPS_PER_SECOND = 40   # how often the flames flicker, whatever the frame rate
BRIGHTNESS = 0.6        # kept low so it glows rather than glares

class FestiveFire:
    FX_NAME = "Festive Fire"
    FX_DESC = "The whole tree flickering with warm firelight"

    def __init__(self, led_array):
        self.led_array = led_array
        n = len(led_array)

        # Each flame eases towards a target brightness that keeps changing
        self.flame = [random() for _ in range(n)]
        self.target = [random() for _ in range(n)]
        self.step_timer = 0

    def step(self):
        for i in range(len(self.flame)):
            if random() < 0.12:
                # New flicker; now and then a gust makes the flame dip low
                self.target[i] = random() * 0.3 if random() < 0.08 else 0.55 + random() * 0.45

            self.flame[i] += (self.target[i] - self.flame[i]) * 0.35

    def render(self, inputs):
        self.step_timer += inputs["time_delta"]
        while self.step_timer >= 1 / STEPS_PER_SECOND:
            self.step_timer -= 1 / STEPS_PER_SECOND
            self.step()

        t = inputs["time"]
        flame = self.flame
        n = len(flame)
        for i in range(n):
            # Neighbouring flames flicker together
            f = (flame[i - 1] + flame[i] * 2 + flame[(i + 1) % n]) / 4

            # Brighter and darker patches drifting slowly along the tree
            patch = 0.25 + (1 - 0.25) * (0.5 + 0.5 * sin(i * 0.1 - t * 0.6) * sin(i * 0.04 + t * 0.35 + 1))

            level = f * patch
            self.led_array[i] = [
                int(255 * level * BRIGHTNESS),
                int((50 + 100 * level) * level * BRIGHTNESS),   # deep orange when dim, golden when bright
                int(20 * level ** 3 * BRIGHTNESS)               # a touch of warmth at the very brightest
            ]
