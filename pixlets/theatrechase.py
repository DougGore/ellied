STEPS_PER_SECOND = 20   # the classic theatre chase steps every 50ms

class TheatreChase:
    FX_NAME = "Theatre chase"
    FX_DESC = "Movie theatre light style chaser animation"

    def __init__(self, led_array):
        self.led_array = led_array
        self.red = 255
        self.green = 255
        self.blue = 255

    def render(self, inputs):
        # Every third LED is lit, and the pattern steps along one LED at a time
        step = int(inputs["time"] * STEPS_PER_SECOND) % 3

        for i in range(len(self.led_array)):
            if i % 3 == step:
                self.led_array[i] = [self.red, self.green, self.blue]
            else:
                self.led_array[i] = [0, 0, 0]
