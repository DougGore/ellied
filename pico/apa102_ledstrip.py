try:
    # MicroPython environment
    from machine import Pin, SPI
except Exception:
    Pin = None
    SPI = None

from micropython_dotstar import DotStar


LED_COUNT = 150
SPI_ID = 0
SCK_PIN = 18
MOSI_PIN = 19
# SPI_ID = 1
# SCK_PIN = 10
# MOSI_PIN = 11

BAUDRATE = 4000000
# BAUDRATE = 500000


class LedStrip:
    """High-level wrapper matching existing LedStrip API: `display(led_array)`.

    Internally uses the `DotStar` class from `micropython_dotstar` which
    provides a more featureful implementation (brightness, pixel ordering,
    slicing, etc.). When running in a non-hardware environment this will
    gracefully become a no-op.

    `led_array` should be indexable and yield [r,g,b] values (0-255).
    """
    def __init__(self, led_count=LED_COUNT, spi_id=SPI_ID, sck=SCK_PIN, mosi=MOSI_PIN, baudrate=BAUDRATE, pixel_order=None):
        self.led_count = led_count
        if SPI is None:
            # Non-hardware environment: create dummy strip
            self.strip = None
            return

        # Create SPI with mode 0 (polarity=0, phase=0) similar to APA102 requirements
        self.spi = SPI(spi_id, sck=sck, mosi=mosi, baudrate=baudrate)

        # Instantiate DotStar wrapper
        self.strip = DotStar(self.spi, self.led_count, auto_write=False)

    def display(self, led_array, scale_brightness=1.0):
        """Write the contents of `led_array` to the strip.

        - `led_array` may be any indexable sequence returning (r,g,b) values.
        - `scale_brightness` scales each channel by 0.0-1.0 before sending.
        """
        if self.strip is None:
            return
        
        # self.strip.brightness = 1.0

        for i in range(0, self.led_count):
            try:
                led = led_array[i]
            except Exception:
                led = (0, 0, 0)

            self.strip[i] = (led[0], led[1], led[2])
            # print("LED {}: R:{} G:{} B:{}".format(i, led[0], led[1], led[2]))

        # Batch write once
        self.strip.show()
        print("LED 0: R:{} G:{} B:{}".format(self.strip[0][0], self.strip[0][1], self.strip[0][2]))
        self.spi.write(b'\x00' * 4) # Send 4 zero bytes as padding
