from math import sin

aurora_colours = [
    [  0, 160, 140],    # Teal, the faint edges of a curtain
    [ 30, 255,  60],    # Green, the bright middle
    [170,   0, 150],    # Magenta, the occasional upper fringe
]

def blend(a, b, amount):
    """Mix colour a towards colour b; amount 0 is all a, 1 is all b."""
    return [a[c] + (b[c] - a[c]) * amount for c in range(3)]

class Aurora:
    FX_NAME = "Aurora Borealis"
    FX_DESC = "Rippling curtains of green and teal on a dark sky, with flashes of magenta"

    def __init__(self, led_array):
        self.led_array = led_array

    def render(self, inputs):
        t = inputs["time"]
        n = len(self.led_array)
        teal, green, magenta = aurora_colours

        for i in range(n):
            x = i / n

            # Two waves drifting opposite ways; curtains form where they meet
            curtain = (sin(x * 20 + t * 0.7) + sin(x * 11 - t * 0.45 + 2)) / 2

            # Only the peaks glow, the rest is dark sky
            glow = max(0, curtain + 0.15) / 1.15

            # A slow third wave brings magenta in now and again
            fringe = max(0, sin(x * 2.1 + t * 0.3) - 0.2) / 0.8

            # Fast, faint ripple running along the curtains
            shimmer = 0.8 + 0.2 * sin(x * 70 - t * 5)

            colour = blend(blend(teal, green, glow), magenta, fringe * 0.7)
            level = glow * glow * shimmer
            self.led_array[i] = [int(c * level) for c in colour]
