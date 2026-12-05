#!/usr/bin/env python3

import clock
from pixlet_manager import PixletManager

def load_strip(config):
    """The strip driver named in config, or the simulator if it can't load here."""
    try:
        strip = __import__("strips." + config.STRIP, None, None, ["x"])
    except ImportError as e:
        print("Can't use the {} strip here ({}), using the simulator".format(config.STRIP, e))
        strip = __import__("strips.simulator", None, None, ["x"])

    return strip.LedStrip(config)

def run(config, fx_name=None, fx_time=60):
    """Run pixlets on the strip described by config, forever.

    With fx_name, run just that pixlet; otherwise move on to the next
    pixlet every fx_time seconds.
    """
    print("Ellie D - The girl with rainbows in her hair")

    led_strip = load_strip(config)
    led_array = [[0, 0, 0] for _ in range(config.LED_COUNT)]
    pixlet_manager = PixletManager("pixlets")

    if fx_name:
        fx_class = pixlet_manager.get_pixlet(fx_name)
        if fx_class is None:
            print("Effect not found!")
            return
    else:
        fx_class = pixlet_manager.next_pixlet()

    fx = fx_class(led_array)
    print(fx.FX_NAME)

    inputs = {
        "time": 0,
        "time_delta": 0,
        "frames": 0
    }

    frame_time = 1 / config.FPS
    start_time = clock.now()
    last_time = start_time
    next_frame = start_time
    fx_start = start_time
    fx_frames = 0

    try:
        while True:
            tick = clock.now()
            inputs["time"] = tick - start_time
            inputs["time_delta"] = tick - last_time
            last_time = tick

            fx.render(inputs)
            led_strip.display(led_array)

            inputs["frames"] += 1
            fx_frames += 1

            if not fx_name and tick - fx_start >= fx_time:
                print("  {:.1f} fps".format(fx_frames / (tick - fx_start)))
                fx_frames = 0
                fx_start = tick

                fx = pixlet_manager.next_pixlet()(led_array)
                print(fx.FX_NAME)

            # Wait for the next frame. If we're running late, start
            # again from now rather than rushing to catch up.
            next_frame += frame_time
            wait = next_frame - clock.now()
            if wait > 0:
                clock.sleep(wait)
            else:
                next_frame = clock.now()

    except KeyboardInterrupt:
        print("  {:.1f} fps".format(fx_frames / (clock.now() - fx_start)))

        for i in range(len(led_array)):
            led_array[i] = [0, 0, 0]

        led_strip.display(led_array)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--fx", help="run just this pixlet (module name, e.g. rocket)")
    parser.add_argument("--time", type=int, default=5, help="seconds per pixlet")
    parser.add_argument("--config", default="tree", help="device config from config/")
    args = parser.parse_args()

    config = __import__("config." + args.config, None, None, ["x"])
    run(config, args.fx, args.time)
