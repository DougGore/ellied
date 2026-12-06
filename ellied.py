#!/usr/bin/env python3

import clock
import layout
from pixlet_manager import PixletManager

def load_strip(config):
    """The strip driver named in config, or the simulator if it can't load here."""
    try:
        strip = __import__("strips." + config.STRIP, None, None, ["x"])
    except ImportError as e:
        print("Can't use the {} strip here ({}), using the simulator".format(config.STRIP, e))
        strip = __import__("strips.simulator", None, None, ["x"])

    return strip.LedStrip(config)

def load_control(config, pixlet_manager, fx_name, fx_time):
    """Home Assistant control, if this device has it and it can start, else None."""
    if not getattr(config, "MQTT_HOST", None):
        return None

    try:
        from control import Control
        from config import secrets
    except ImportError as e:
        print("No Home Assistant control here ({})".format(e))
        return None

    # Home Assistant lists effects by name, so map each FX_NAME to its module
    effects = {}
    for name in pixlet_manager.names:
        effects[pixlet_manager.get_pixlet(name).FX_NAME] = name

    return Control(config, secrets, effects, fx_name, fx_time)

def blank(led_strip, led_array):
    for i in range(len(led_array)):
        led_array[i] = [0, 0, 0]

    led_strip.display(led_array)

def run(config, fx_name=None, fx_time=60):
    """Run pixlets on the strip described by config, forever.

    With fx_name, run just that pixlet; otherwise move on to the next
    pixlet every fx_time seconds. If the device has Home Assistant control,
    Home Assistant can change all of that while it runs.
    """
    print("Ellie D - The girl with rainbows in her hair")

    led_strip = load_strip(config)
    led_array = [[0, 0, 0] for _ in range(config.LED_COUNT)]
    pixlet_manager = PixletManager("pixlets")

    if fx_name and pixlet_manager.get_pixlet(fx_name) is None:
        print("Effect not found!")
        return

    control = load_control(config, pixlet_manager, fx_name, fx_time)

    # time and frames count from when the current pixlet started
    inputs = {
        "time": 0,
        "time_delta": 0,
        "frames": 0,
        "positions": layout.load_positions(config)   # (x, y) per LED, see layout.py
    }

    # The clock counts whole microseconds (see clock.py)
    frame_us = 1000000 // config.FPS
    next_frame = clock.now_us()
    fx = None   # started on the first frame

    try:
        while True:
            tick = clock.now_us()

            if control:
                # Pick up whatever Home Assistant has asked for
                fx_name = control.fx_name
                fx_time = control.fx_time
                led_strip.set_brightness(control.brightness / 255)

                if control.power_off_requested and not control.shutting_down:
                    blank(led_strip, led_array)
                    control.power_off()

                if not control.on or control.shutting_down:
                    # Dark: check back a few times a second, and start a
                    # fresh pixlet when we're switched back on
                    blank(led_strip, led_array)
                    fx = None
                    clock.sleep_us(200000)
                    next_frame = clock.now_us()
                    continue

                if control.effect_changed:
                    control.effect_changed = False
                    fx = None

            # Start the first pixlet, or the next one when cycling
            if fx is None or (not fx_name and inputs["time"] >= fx_time):
                if fx is not None and inputs["time"] > 0:
                    print("  {:.1f} fps".format(inputs["frames"] / inputs["time"]))

                if fx_name:
                    fx = pixlet_manager.get_pixlet(fx_name)(led_array)
                else:
                    fx = pixlet_manager.next_pixlet()(led_array)

                print(fx.FX_NAME)
                if control:
                    control.set_show(fx.FX_NAME)

                inputs["frames"] = 0
                fx_start = tick
                last_tick = tick

            inputs["time"] = (tick - fx_start) / 1000000
            inputs["time_delta"] = (tick - last_tick) / 1000000
            last_tick = tick

            fx.render(inputs)
            led_strip.display(led_array)
            inputs["frames"] += 1

            # Wait for the next frame. If we're running late, start
            # again from now rather than rushing to catch up.
            next_frame += frame_us
            wait = next_frame - clock.now_us()
            if wait > 0:
                clock.sleep_us(wait)
            else:
                next_frame = clock.now_us()

    except KeyboardInterrupt:
        if inputs["time"] > 0:
            print("  {:.1f} fps".format(inputs["frames"] / inputs["time"]))

        blank(led_strip, led_array)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--fx", help="run just this pixlet (module name, e.g. rocket)")
    parser.add_argument("--time", type=int, default=5, help="seconds per pixlet")
    parser.add_argument("--config", default="tree", help="device config from config/")
    args = parser.parse_args()

    config = __import__("config." + args.config, None, None, ["x"])
    run(config, args.fx, args.time)
