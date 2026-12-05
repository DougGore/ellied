from machine import SPI, Pin
# spi = SPI(0, baudrate=500000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(19))
spi = SPI(1, baudrate=500000, polarity=0, phase=0, sck=Pin(10), mosi=Pin(11))

num_leds = 100
buf = bytearray()
buf += b'\x00\x00\x00\x00'                       # start frame
for _ in range(num_leds):
    buf += b'\xFF\xFF\xFF\xFF'                   # per-LED: 0xFF, B=255, G=255, R=255 (global=31)
buf += b'\xFF' * 64                              # long end frame (safe)
spi.write(buf)
