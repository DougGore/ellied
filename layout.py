# Where each LED is, for pixlets that draw by position (inputs["positions"]).
#
# Positions are (x, y) from 0 to 1, with (0, 0) at the bottom left. x and y
# use the same scale, so circles stay round: on a tree, y runs from the
# bottom to the top and x covers a narrower band around 0.5.
#
# A device's config names its map with MAP (made by tools/map_tree.py). If
# there's no map, the strip is treated as a straight line up the middle.
# Works under both CPython and MicroPython.

def straight_line(count):
    """LEDs evenly spaced from the bottom to the top."""
    return [(0.5, i / max(count - 1, 1)) for i in range(count)]

def load_positions(config):
    name = getattr(config, "MAP", None)
    if name:
        try:
            positions = __import__("config." + name, None, None, ["x"]).POSITIONS
            if len(positions) == config.LED_COUNT:
                return positions
            print("LED map {} has {} LEDs, not {}".format(name, len(positions), config.LED_COUNT))
        except ImportError as e:
            print("No LED map yet ({})".format(e))

    return straight_line(config.LED_COUNT)
