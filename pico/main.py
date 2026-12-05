# !/usr/bin/env python3

try:
    import numpy as np
except Exception:
    np = None

try:
    import time as _time
    if hasattr(_time, 'sleep_ms') and hasattr(_time, 'ticks_ms'):
        def sleep(seconds):
            _time.sleep_ms(int(seconds * 1000))

        def time():
            return _time.ticks_ms() / 1000.0
    else:
        def sleep(seconds):
            _time.sleep(seconds)

        def time():
            return _time.time()
except Exception:
    from time import time, sleep

# Prefer APA102 wrapper when available; fall back to existing LedStrip
try:
    from apa102_ledstrip import LedStrip
except Exception:
    from ledstrip import LedStrip
from pixlet_manager import PixletManager

# argparse may not exist on MicroPython; provide a simple fallback so `args.fx` is available
try:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--fx', help='Run a single fx by name', default=None)
    args = parser.parse_args()
except Exception:
    class _Args:
        fx = "holidays"
    args = _Args()

# NUM_LEDS = 90   # adjust to your strip length
NUM_LEDS = 4   # adjust to your strip length

if __name__ == "__main__":
    multi_fx = True

    print("Ellie D - The girl with rainbows in her hair")

    led_strip = LedStrip(NUM_LEDS)
    if np is not None:
        led_array = np.empty([NUM_LEDS, 3], dtype=np.uint8)
    else:
        # Use a list of 3-byte bytearrays (one per LED) so each LED can be updated independently
        led_array = [bytearray(3) for _ in range(NUM_LEDS)]


    start_time = time()
    last_time = start_time

    inputs = {
        "time": 0,
        "time_delta": 0,
        "frames": 0
    }

    pixlet_manager = PixletManager("pixlets")

    if args.fx:
        multi_fx = False
        fx_class = pixlet_manager.get_pixlet(args.fx)
    else:
        fx_class = pixlet_manager.next_pixlet()
    
    fx = fx_class(led_array)

    fx_timeout = 30

    try:
        while True:
            fx.render(inputs)

            tick = time()

            inputs["time"] = tick - start_time
            inputs["time_delta"] = tick - last_time
            inputs["frames"] += 1
            print(f"Time: {inputs['time']:.2f}s, Frame: {inputs['frames']}, FPS: {inputs['frames']/inputs['time']:.2f}")

            last_time = tick

            led_strip.display(led_array)
            # sleep(50 / 1000.0)
            sleep(1)

            if multi_fx:
                fx_timeout -= inputs["time_delta"]

                if fx_timeout < 0:
                    fx_timeout += 30
        
                    fx_class = pixlet_manager.next_pixlet()
                    fx = fx_class(led_array)
                    print(fx.FX_NAME)
    except KeyboardInterrupt:
        for i in range(len(led_array)):
            led_array[i] = [0, 0, 0]

        led_strip.display(led_array)

