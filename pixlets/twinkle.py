from random import randint, choice

TWINKLE_COUNT = 20

class Twinkle:
    FX_NAME = "Twinkle"
    FX_DESC = "Random flashes of white light"

    def __init__(self, led_array):
        self.led_array = led_array

        for index in range(len(self.led_array)):
            self.led_array[index] = [0, 0, 0]

        # Each twinkle is [led, brightness]
        self.twinkles = []
        for _ in range(min(TWINKLE_COUNT, len(self.led_array))):
            self.twinkles.append([self.free_led(), randint(127, 255)])

    def free_led(self):
        """Pick a random LED that isn't already twinkling."""
        in_use = [twinkle[0] for twinkle in self.twinkles]
        return choice([i for i in range(len(self.led_array)) if i not in in_use])

    def render(self, inputs):
        fade = inputs["time_delta"] * 128

        for twinkle in self.twinkles:
            led, value = twinkle

            if value <= 0:
                # Faded out: turn it off and start a new twinkle elsewhere
                self.led_array[led] = [0, 0, 0]
                twinkle[0] = self.free_led()
                twinkle[1] = 255
            else:
                level = int(value)
                self.led_array[led] = [level, level, level]
                twinkle[1] -= fade
