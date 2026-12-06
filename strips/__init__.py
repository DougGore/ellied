# Strip drivers. Each module has a LedStrip(config) class with a
# display(led_array) method; config.STRIP picks which one to use.
# Drivers for devices with Home Assistant control also have
# set_brightness(fraction), 0 to 1 of the config's BRIGHTNESS.

def clamp(value):
    """A whole number from 0 to 255, whatever a pixlet gave us."""
    return max(0, min(255, int(value)))

def gamma_table(gamma):
    """Lookup from pixlet brightness (0-255) to LED brightness (0-255).

    LEDs light linearly but eyes see brightness on a curve, so without this,
    fades look like they hold bright and then drop off suddenly, and dim
    colours look washed out. 1.0 leaves values unchanged; about 2 is typical.
    """
    return [int(255 * (i / 255) ** gamma + 0.5) for i in range(256)]
