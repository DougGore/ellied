STEPS_PER_SECOND = 3    # the classic 20 (every 50ms) is far too intense on the tree
FADE = 0.5              # how much of each step is spent fading to the next

class TheatreChase:
    FX_NAME = "Theatre chase"
    FX_DESC = "Movie theatre light style chaser animation"

    def __init__(self, led_array):
        self.led_array = led_array
        # Soft warm white: full white is too harsh
        self.red = 170
        self.green = 125
        self.blue = 70

    def render(self, inputs):
        # Every third LED is lit, and the pattern steps along one LED at a time
        position = inputs["time"] * STEPS_PER_SECOND
        step = int(position) % 3

        # Hold steady, then fade over to the next LED at the end of the step
        mix = max(0, (position % 1 - (1 - FADE)) / FADE)

        for i in range(len(self.led_array)):
            if i % 3 == step:
                level = 1 - mix
            elif i % 3 == (step + 1) % 3:
                level = mix
            else:
                level = 0

            self.led_array[i] = [int(self.red * level), int(self.green * level), int(self.blue * level)]
