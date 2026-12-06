# WS281x (NeoPixel) strip on a Raspberry Pi, driven by rpi_ws281x.
# Needs root to reach the hardware.

from rpi_ws281x import Adafruit_NeoPixel, WS2811_STRIP_GRB
from strips import clamp, gamma_table

LED_FREQ_HZ = 800000  # LED signal frequency in hertz (usually 800khz)
LED_DMA     = 10      # DMA channel to use for generating signal (try 10)
LED_INVERT  = False   # True to invert the signal (when using NPN transistor level shift)
LED_CHANNEL = 0       # set to '1' for GPIOs 13, 19, 41, 45 or 53

class LedStrip:
    def __init__(self, config):
        self.strip = Adafruit_NeoPixel(config.LED_COUNT, config.LED_PIN, LED_FREQ_HZ, LED_DMA,
                                       LED_INVERT, config.BRIGHTNESS, LED_CHANNEL, WS2811_STRIP_GRB)
        self.strip.begin()
        self.gamma = gamma_table(config.GAMMA)
        self.max_brightness = config.BRIGHTNESS
        self.brightness = config.BRIGHTNESS

    def set_brightness(self, fraction):
        """Dim the whole strip, as a fraction of the config's BRIGHTNESS."""
        brightness = int(self.max_brightness * fraction)
        if brightness != self.brightness:
            self.brightness = brightness
            self.strip.setBrightness(brightness)

    def display(self, led_array):
        gamma = self.gamma

        for i in range(0, self.strip.numPixels()):
            r, g, b = led_array[i]
            self.strip.setPixelColorRGB(i, gamma[clamp(r)], gamma[clamp(g)], gamma[clamp(b)])

        self.strip.show()
