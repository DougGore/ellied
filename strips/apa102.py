# APA102 / DotStar strip on a Raspberry Pi Pico, over SPI. Also works with
# SK9822 clones, which are often sold as APA102 but need an extra reset frame.

from machine import Pin, SPI
from strips import clamp, gamma_table

class LedStrip:
    def __init__(self, config):
        self.led_count = config.LED_COUNT
        self.gamma = gamma_table(config.GAMMA)
        self.spi = SPI(config.SPI_ID, baudrate=config.SPI_BAUDRATE, polarity=0, phase=0,
                       sck=Pin(config.SCK_PIN), mosi=Pin(config.MOSI_PIN))

        # The whole strip goes out in one write:
        #   start frame: 4 zero bytes
        #   4 bytes per LED: 0b111 + 5 bit global brightness, then blue, green, red
        #   reset frame: 4 zero bytes (SK9822s need it, APA102s ignore it)
        #   end frame: a zero bit per two LEDs, to clock data through to the end of the strip
        end_length = 4 + (self.led_count + 15) // 16
        self.buffer = bytearray(4 + 4 * self.led_count + end_length)

        brightness = max(0, min(31, config.BRIGHTNESS))
        for i in range(self.led_count):
            self.buffer[4 + 4 * i] = 0b11100000 | brightness

    def display(self, led_array):
        buffer = self.buffer
        gamma = self.gamma

        for i in range(self.led_count):
            r, g, b = led_array[i]
            j = 4 + 4 * i
            buffer[j + 1] = gamma[clamp(b)]
            buffer[j + 2] = gamma[clamp(g)]
            buffer[j + 3] = gamma[clamp(r)]

        self.spi.write(buffer)
