# The Christmas tree: Raspberry Pi 3 driving a 150 LED WS281x strip
# snaked around the tree.

STRIP = "ws281x"
LED_COUNT = 150
LED_PIN = 18        # GPIO 18 uses PWM
# 0 for darkest, 255 for brightest. Full is eye-watering up close, so start
# at half; Home Assistant's slider covers the whole range and is remembered
# in config/saved.json.
BRIGHTNESS = 128

# Gamma correction (see strips/gamma_table). 1.0 is off. Tried 2.2 on the
# tree (Dec 2026): no visible gain on fades at this brightness, it just made
# dim colours darker, and effects were tuned by eye without it. Left off.
GAMMA = 1.0

# Where each LED is on the tree (config/tree_map.py, made by tools/map_tree.py)
MAP = "tree_map"

# Home Assistant control over MQTT (see control.py). The login goes in
# config/secrets.py, which isn't in git: copy config/secrets_example.py.
MQTT_HOST = "homeassistant.local"
MQTT_PORT = 1883
DEVICE_ID = "tree"                  # used in MQTT topics and Home Assistant ids
DEVICE_NAME = "Christmas Tree"      # what Home Assistant calls it
POWER_OFF_COMMAND = "systemctl poweroff"

# Frames per second. The strip tops out at about 160 fps; 100 keeps
# motion as smooth as it was before the frame rate was fixed (about
# 107 fps for the busier effects) and leaves the Pi some spare time.
FPS = 100
