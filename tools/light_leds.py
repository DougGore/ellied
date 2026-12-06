#!/usr/bin/env python3
# Lights LEDs on request, for tools/map_tree.py. Runs on the Pi, as root, with
# Ellie D stopped. Reads one command per line and answers "ok" once the strip
# shows it:
#   off    every LED off
#   all    every LED on, dimly (for the reference photo)
#   <n>    just LED n, in white

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import tree
from strips.ws281x import LedStrip

WHITE = [255, 255, 255]
DIM = [60, 60, 60]
OFF = [0, 0, 0]

strip = LedStrip(tree)
leds = [OFF] * tree.LED_COUNT

for line in sys.stdin:
    command = line.strip()
    if command == "all":
        leds = [DIM] * tree.LED_COUNT
    else:
        leds = [OFF] * tree.LED_COUNT
        if command.isdigit():
            leds[int(command)] = WHITE

    strip.display(leds)
    print("ok", flush=True)

strip.display([OFF] * tree.LED_COUNT)
