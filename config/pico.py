# The standalone strip: an original Raspberry Pi Pico (RP2040, 264KB RAM,
# 32-bit floats) driving an APA102 strip over SPI.

STRIP = "apa102"
LED_COUNT = 90

# SPI0 on GP18 (clock) and GP19 (data). The Pico's 3.3V signals are below
# what a 5V APA102 strictly needs, so keep the clock slow unless there's a
# level shifter (e.g. 74AHCT125) between the Pico and the strip.
SPI_ID = 0
SCK_PIN = 18
MOSI_PIN = 19
SPI_BAUDRATE = 1000000

BRIGHTNESS = 8      # the APA102's own global brightness: 0 to 31

# Gamma correction makes fades and dim colours look more natural (see
# strips/gamma_table). 1.0 is off. On trial, not yet decided.
GAMMA = 1.0

FPS = 50
