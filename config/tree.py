# The Christmas tree: Raspberry Pi 3 driving a 150 LED WS281x strip
# snaked around the tree.

STRIP = "ws281x"
LED_COUNT = 150
LED_PIN = 18        # GPIO 18 uses PWM
BRIGHTNESS = 64     # 0 for darkest, 255 for brightest

# Gamma correction makes fades and dim colours look more natural (see
# strips/gamma_table). 1.0 is off. On trial, not yet decided.
GAMMA = 1.0

# Frames per second. The strip tops out at about 160 fps; 100 keeps
# motion as smooth as it was before the frame rate was fixed (about
# 107 fps for the busier effects) and leaves the Pi some spare time.
FPS = 100
