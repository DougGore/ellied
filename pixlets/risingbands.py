# Rising Bands Pixlet
#
# Bands of colour climbing the real tree (inputs["positions"]), one after
# another, blending softly where they meet.

from math import floor

BAND_HEIGHT = 0.2   # as a share of the tree's height
SPEED = 0.12        # tree heights per second
SOFT = 0.4          # how much of each band blends into the next

colours = [
    [255,   0,   0],    # Red
    [  0, 200,   0],    # Green
    [255, 150,   0],    # Gold
    [255, 255, 255]     # White
]


class RisingBands:
    FX_NAME = "Rising Bands"
    FX_DESC = "Bands of colour climbing the tree"

    def __init__(self, led_array):
        self.led_array = led_array

    def render(self, inputs):
        shift = inputs["time"] * SPEED

        for i, (x, y) in enumerate(inputs["positions"]):
            # Which band this LED is in, and how far up it
            place = (y - shift) / BAND_HEIGHT
            band = floor(place)
            up = place - band

            colour = colours[band % len(colours)]
            if up > 1 - SOFT:
                # Near the top of the band: blend into the band above
                above = colours[(band + 1) % len(colours)]
                mix = (up - (1 - SOFT)) / SOFT
                colour = [int(a + (b - a) * mix) for a, b in zip(colour, above)]

            self.led_array[i] = colour
