from machine import Pin, SPI
# from apa102 import APA102
from utime import sleep

pin = Pin("LED", Pin.OUT)
# strip = APA102(Pin.SCLK, Pin.MOSI, brightness=8) # 1 LED, no data pin, max brightness

class APA102:
    """
    Simple APA102/DotStar driver.
    """
    def __init__(self, n, spi):
        self.n = n
        self.spi = spi
        self.buf = bytearray(n * 4)
        self.clear()

    def clear(self):
        for i in range(self.n):
            self.set_pixel(i, 0, 0, 0, 0)
        self.show()

    def set_pixel(self, i, r, g, b, brightness=31):
        # Brightness is 0–31
        if brightness < 0:
            brightness = 0
        elif brightness > 31:
            brightness = 31

        r = int(r) & 0xFF
        g = int(g) & 0xFF
        b = int(b) & 0xFF

        self.buf[i*4]   = 0b11100000 | (brightness & 0b11111)
        self.buf[i*4+1] = b
        self.buf[i*4+2] = g
        self.buf[i*4+3] = r

    def show(self):
        # Build a single frame: start + LED frames + end
        start = b'\x00\x00\x00\x00'
        end_len = (self.n + 15) // 16
        end = b'\xff' * end_len
        # Single atomic write reduces chance of timing gaps causing flicker
        self.spi.write(start + self.buf + end)

# Tiny rainbow chase example
def wheel(pos):
    # pos = 0–255
    if pos < 85:
        return (255 - pos*3, 0, pos*3)
    elif pos < 170:
        pos -= 85
        return (0, pos*3, 255 - pos*3)
    else:
        pos -= 170
        return (pos*3, 255 - pos*3, 0)

NUM_LEDS = 3   # adjust to your strip length

spi = SPI(
    0,
    baudrate=4000000,
    sck=Pin(18),
    mosi=Pin(19),
    polarity=0,
    phase=0
)

leds = APA102(NUM_LEDS, spi)

print("LED starts flashing...")
while True:
    # for offset in range(256):
    for i in range(NUM_LEDS):
        r, g, b = 128, 128, 0 #wheel((i * 8 + offset) & 255)
        leds.set_pixel(i, r, g, b, 1)

    leds.show()
    sleep(0.1)
        # sleep(0.1)

    try:
        pin.toggle()
        # sleep(1) # sleep 1sec
    except KeyboardInterrupt:
        break
pin.off()
print("Finished.")
