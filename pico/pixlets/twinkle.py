from random import randint, random, choice

# Provide a simple sample fallback for MicroPython
try:
    from random import sample
except Exception:
    def sample(population, k):
        # naive reservoir-like sample without replacement
        population = list(population)
        out = []
        for _ in range(min(k, len(population))):
            idx = randint(0, len(population) - 1)
            out.append(population.pop(idx))
        return out

class Twinkle:
    FX_NAME = "Twinkle"
    FX_DESC = "Random flashes of white light"

    def __init__(self, led_array):
        self.led_array = led_array

        for index in range(len(self.led_array)):
            self.led_array[index] = [0, 0, 0]

        indices = sample(range(0, len(self.led_array)), min(20, len(self.led_array)))
        values = sample(range(127, 255), len(indices))

        self.twinkles = list(map(list, zip(indices, values)))

    def render(self, _):
        for index, twinkle in enumerate(self.twinkles):
            led, value = twinkle

            self.led_array[led] = [value, value, value]
            # self.twinkles[1] -= 1

            if value == 0:
                indices = [i[0] for i in self.twinkles]
                not_in_S = choice([x for x in range(len(self.led_array)) if x not in indices])
                self.twinkles[index] = [not_in_S, 255]
            else:
                twinkle[1] -= 1
