from math import sin, pi

candy_colours = [
    [255,   0,   0],    # Red
    [255, 190, 150],    # Warm white (full white looks blue-ish on these LEDs)
]

STRIPE_WIDTH = 8        # LEDs per stripe
SPEED = 5               # LEDs per second

class CandyCane:
    FX_NAME = "Candy Cane Spiral"
    FX_DESC = "Red and white candy cane stripes winding around the tree"

    def __init__(self, led_array):
        self.led_array = led_array

    def render(self, inputs):
        offset = inputs["time"] * SPEED
        red, white = candy_colours

        for i in range(len(self.led_array)):
            # A sine wave pushed past -1..1 and clipped gives solid stripes with
            # soft edges, which glide smoothly between LEDs as they move
            wave = sin(pi * (i + offset) / STRIPE_WIDTH) * 3
            mix = max(-1, min(1, wave)) * 0.5 + 0.5

            self.led_array[i] = [int(red[c] + (white[c] - red[c]) * mix) for c in range(3)]
