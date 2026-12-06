from math import sin, floor
from random import random, randint

SNOWFLAKES_PER_SECOND = 2.5
SNOW_DRIFT = 10         # how many LEDs deep the snow can settle at the bottom

class FallingSnow:
    FX_NAME = "Falling Snow"
    FX_DESC = "Snowflakes drifting down the tree and settling at the bottom"

    def __init__(self, led_array):
        self.led_array = led_array
        self.num_leds = len(led_array)
        self.snowflakes = []
        self.settled = 0    # how deep the settled snow is, in LEDs

        # Start with snow already falling all the way down the tree
        for _ in range(int(SNOWFLAKES_PER_SECOND * self.num_leds / 9)):
            self.add_snowflake(random() * self.num_leds)

    def add_snowflake(self, position):
        self.snowflakes.append({
            'position': position,
            'brightness': randint(150, 255),
            'speed': random() * 8 + 5,  # LEDs per second
            'twinkle_phase': random() * 6.28,
            'twinkle_speed': random() * 2 + 1
        })

    def add_light(self, index, brightness):
        """Add cool white light to an LED, on top of what's there."""
        if 0 <= index < self.num_leds:
            r, g, b = self.led_array[index]
            self.led_array[index] = [
                min(255, r + int(brightness * 0.8)),    # Slight red for white
                min(255, g + int(brightness * 0.95)),   # More green
                min(255, b + brightness)                # Full blue for cool tone
            ]

    def render(self, inputs):
        dt = inputs["time_delta"]

        if random() < SNOWFLAKES_PER_SECOND * dt:
            self.add_snowflake(self.num_leds - 1)

        for i in range(self.num_leds):
            self.led_array[i] = [0, 0, 0]

        # Settled snow glows softly at the bottom
        for i in range(int(self.settled) + 1):
            depth = min(1, self.settled - i)
            self.add_light(i, int(60 * depth))

        for snowflake in self.snowflakes:
            snowflake['position'] -= snowflake['speed'] * dt
            snowflake['twinkle_phase'] += dt * snowflake['twinkle_speed']

            # Gentle pulsing twinkle
            twinkle = abs(sin(snowflake['twinkle_phase'])) * 0.4 + 0.6
            brightness = snowflake['brightness'] * twinkle

            # Share the flake between the two LEDs it sits between, so it glides
            # smoothly instead of jumping from LED to LED
            below = floor(snowflake['position'])
            share = snowflake['position'] - below
            self.add_light(below, int(brightness * (1 - share)))
            self.add_light(below + 1, int(brightness * share))

        # Flakes reaching the bottom settle, and the settled snow slowly melts
        landed = [s for s in self.snowflakes if s['position'] < self.settled]
        self.snowflakes = [s for s in self.snowflakes if s['position'] >= self.settled]
        self.settled = min(SNOW_DRIFT, self.settled + len(landed) * 0.2)
        self.settled = max(0, self.settled - dt * 0.1)
