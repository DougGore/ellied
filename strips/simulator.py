# Desktop stand-in for a real strip. Shows the strip in a vrtneopixel window
# if that's installed, otherwise runs without showing anything.

try:
    from vrtneopixel import Adafruit_NeoPixel
except ImportError:
    Adafruit_NeoPixel = None

from strips import clamp, gamma_table

class LedStrip:
    def __init__(self, config):
        self.led_count = config.LED_COUNT
        self.gamma = gamma_table(config.GAMMA)

        if Adafruit_NeoPixel is None:
            print("Simulator: vrtneopixel isn't installed, so nothing will be shown")
            self.strip = None
            return

        self.strip = Adafruit_NeoPixel([1, config.LED_COUNT], 18, 800000, 10, False, 255, led_size=7)
        self.strip.begin()

    def set_brightness(self, fraction):
        pass

    def display(self, led_array):
        if self.strip is None:
            return

        gamma = self.gamma

        for i in range(self.led_count):
            r, g, b = led_array[i]
            self.strip.setPixelColorRGB(i, gamma[clamp(r)], gamma[clamp(g)], gamma[clamp(b)])

        self.strip.show()
