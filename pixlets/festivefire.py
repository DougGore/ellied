from random import randint

# The classic 1D fire: every LED has a heat. Heat cools, drifts up the strip,
# and new sparks flare at the bottom. Heat is then shown as fire colours.
STEPS_PER_SECOND = 40   # how often the fire moves on, whatever the frame rate
COOLING = 100           # higher for shorter flames
SPARKING = 120          # higher for a more roaring fire (chance in 255 of a new spark)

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
    FX_DESC = "A cosy log fire with flames licking up from the bottom of the tree"

    def __init__(self, led_array):
        self.led_array = led_array
        self.heat = [0] * len(led_array)
        self.step_timer = 0

        # Start with the fire already going
        for _ in range(STEPS_PER_SECOND * 2):
            self.step()

    def step(self):
        heat = self.heat
        n = len(heat)

        # Everything cools a little
        for i in range(n):
            heat[i] = max(0, heat[i] - randint(0, COOLING * 10 // n + 2))

        # Heat drifts up and spreads out
        for i in range(n - 1, 1, -1):
            heat[i] = (heat[i - 1] + heat[i - 2] * 2) // 3

        # New sparks near the bottom
        if randint(0, 255) < SPARKING:
            i = randint(0, 7)
            heat[i] = min(255, heat[i] + randint(160, 255))

    def render(self, inputs):
        self.step_timer += inputs["time_delta"]
        while self.step_timer >= 1 / STEPS_PER_SECOND:
            self.step_timer -= 1 / STEPS_PER_SECOND
            self.step()

        for i in range(len(self.led_array)):
            self.led_array[i] = heat_colour(self.heat[i])
