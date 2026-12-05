# The Christmas tree: Raspberry Pi 3 driving a 150 LED WS281x strip
# snaked around the tree.

LED_COUNT = 150

# Frames per second. The strip tops out at about 160 fps; 100 keeps
# motion as smooth as it was before the frame rate was fixed (about
# 107 fps for the busier effects) and leaves the Pi some spare time.
FPS = 100
