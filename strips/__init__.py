# Strip drivers. Each module has a LedStrip(config) class with a
# display(led_array) method; config.STRIP picks which one to use.

def clamp(value):
    """A whole number from 0 to 255, whatever a pixlet gave us."""
    return max(0, min(255, int(value)))
