from math import sin
from random import random

# Every LED is its own flickering flame, so the whole tree glows like candles.
STEPS_PER_SECOND = 40   # how often the flames flicker, whatever the frame rate

def heat_colour(heat):
    """0-255 heat as fire: black, then deep red, orange and a warm yellow."""
    if heat < 85:
        return [heat * 3, 0, 0]
    elif heat < 170:
        return [255, (heat - 85) * 2, 0]
    else:
        return [255, 170 + (heat - 170), (heat - 170) // 2]

class FestiveFire:
    FX_NAME = "Festive Fire"
    FX_DESC = "The whole tree flickering like candle flames"

    def __init__(self, led_array):
        self.led_array = led_array
        n = len(led_array)

        # Each flame eases towards a target brightness that keeps changing
        self.flame = [random() for _ in range(n)]
        self.target = [random() for _ in range(n)]
        self.step_timer = 0

    def step(self):
        for i in range(len(self.flame)):
            if random() < 0.08:
                # New flicker; now and then a gust makes the flame dip low
                self.target[i] = random() * 0.25 if random() < 0.05 else 0.5 + random() * 0.5

            self.flame[i] += (self.target[i] - self.flame[i]) * 0.3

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
            patch = 0.5 + 0.5 * sin(i * 0.12 - t * 0.6) * sin(i * 0.05 + t * 0.35 + 1)

            heat = 20 + f * patch * 160
            self.led_array[i] = heat_colour(int(heat))
