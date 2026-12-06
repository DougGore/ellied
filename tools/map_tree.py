#!/usr/bin/env python3
"""Find where each LED is on the tree, with a camera on this Mac.

Lights one LED at a time (through tools/light_leds.py on the Pi), finds the
bright spot in the camera picture, and writes config/tree_map.py. LEDs the
camera can't see are guessed from their neighbours along the strip. Also
saves tools/tree_map_check.jpg, a photo with every LED numbered, to check by eye.

Desktop only: needs OpenCV, in its own environment (see tools/README.md).

  tools/venv/bin/python tools/map_tree.py --preview   # line up the camera
  tools/venv/bin/python tools/map_tree.py             # map the tree
  tools/venv/bin/python tools/map_tree.py --again     # remake the map from the saved photos
"""

import argparse
import datetime
import os
import subprocess
import time

import cv2

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_FILE = os.path.join(REPO, "config", "tree_map.py")
CHECK_PHOTO = os.path.join(REPO, "tools", "tree_map_check.jpg")
TREE_PHOTO = os.path.join(REPO, "tools", "tree_map_area.jpg")      # where it searched
PHOTOS = os.path.join(REPO, "tools", "map_photos")    # every photo taken, to analyse --again

LED_COUNT = 150
SETTLE = 0.5        # seconds for the camera to catch up after an LED changes
MIN_BRIGHTER = 85   # brighter than this is the LED itself; less is its glow on something else
TREE_MARGIN = 60    # pixels around the lit tree to search, for LEDs hidden in the branches


class Tree:
    """The Pi's LEDs, lit by tools/light_leds.py over ssh. Ellie D is paused meanwhile."""

    def __init__(self, host, folder):
        self.host = host
        command = "sudo systemctl stop ellied && cd {} && sudo python3 -u tools/light_leds.py".format(folder)
        self.ssh = subprocess.Popen(["ssh", host, command], text=True,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def show(self, command):
        self.ssh.stdin.write(command + "\n")
        self.ssh.stdin.flush()
        if self.ssh.stdout.readline().strip() != "ok":
            raise RuntimeError("the Pi stopped answering")

    def close(self):
        """Turn the LEDs off and start Ellie D again."""
        self.ssh.stdin.close()
        self.ssh.wait()
        subprocess.run(["ssh", self.host, "sudo systemctl start ellied"])


def photo(camera):
    """A photo taken SETTLE seconds from now. The camera keeps a few frames
    queued up, so keep reading until it has caught up."""
    end = time.time() + SETTLE
    while True:
        ok, frame = camera.read()
        if not ok:
            raise RuntimeError("the camera stopped giving pictures")
        if time.time() >= end:
            return frame


def find_tree(lit, dark):
    """Where the tree is in the picture: everywhere that got brighter with
    all the LEDs on, plus a margin. Searching only there means other lights
    in the room (a TV backlight, a lamp) can't be mistaken for an LED."""
    brighter = cv2.GaussianBlur(cv2.subtract(cv2.cvtColor(lit, cv2.COLOR_BGR2GRAY), dark), (15, 15), 0)
    # The LEDs themselves, not the glow they cast on the walls: a share of the brightest
    _, brightest, _, _ = cv2.minMaxLoc(brighter)
    _, tree = cv2.threshold(brighter, max(20, brightest * 0.3), 255, cv2.THRESH_BINARY)
    grow = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * TREE_MARGIN, 2 * TREE_MARGIN))
    return cv2.dilate(tree, grow)


def find_led(frame, dark, tree):
    """Where the brightest spot is, in pixels, and how much brighter it got."""
    brighter = cv2.subtract(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), dark)
    brighter = cv2.GaussianBlur(brighter, (15, 15), 0)   # one bright spot, not stray pixels
    brighter = cv2.bitwise_and(brighter, tree)           # and only on the tree
    _, brightest, _, where = cv2.minMaxLoc(brighter)
    return where, brightest


def fill_gaps(pixels):
    """Guess the LEDs the camera missed: halfway along the strip between the
    nearest ones it saw (or the same as the nearest, at the ends)."""
    seen = [i for i, p in enumerate(pixels) if p is not None]
    if not seen:
        raise RuntimeError("the camera didn't see any LEDs")

    filled = list(pixels)
    for i, p in enumerate(pixels):
        if p is not None:
            continue
        before = [s for s in seen if s < i]
        after = [s for s in seen if s > i]
        if before and after:
            a, b = before[-1], after[0]
            share = (i - a) / (b - a)
            filled[i] = (pixels[a][0] + (pixels[b][0] - pixels[a][0]) * share,
                         pixels[a][1] + (pixels[b][1] - pixels[a][1]) * share)
        else:
            filled[i] = pixels[before[-1] if before else after[0]]
    return filled


def to_positions(pixels):
    """Pixels to (x, y) from 0 to 1, bottom left (0, 0). The tree's height
    is 1, x uses the same scale (centred on 0.5) so circles stay round."""
    xs = [p[0] for p in pixels]
    ys = [p[1] for p in pixels]
    height = max(max(ys) - min(ys), 1)
    middle = (min(xs) + max(xs)) / 2
    return [(round(0.5 + (x - middle) / height, 3),
             round((max(ys) - y) / height, 3))     # pictures count y down from the top
            for x, y in pixels]


def write_map(positions, guessed):
    with open(MAP_FILE, "w") as f:
        f.write("# Where each LED is on the tree, made by tools/map_tree.py on {}.\n"
                .format(datetime.date.today()))
        f.write("# (x, y) from 0 to 1, bottom left (0, 0), same scale both ways (see layout.py).\n\n")
        f.write("# LEDs the camera couldn't see, guessed from their neighbours\n")
        f.write("GUESSED = {}\n\n".format(guessed))
        f.write("POSITIONS = [\n")
        for i, (x, y) in enumerate(positions):
            f.write("    ({:.3f}, {:.3f}),   # {}\n".format(x, y, i))
        f.write("]\n")


def save_check_photo(reference, pixels, guessed):
    """The dim reference photo with each LED circled and numbered: green
    where the camera saw it, red where it was guessed."""
    for i, (x, y) in enumerate(pixels):
        colour = (0, 0, 255) if i in guessed else (0, 255, 0)
        centre = (int(x), int(y))
        cv2.circle(reference, centre, 6, colour, 1)
        cv2.putText(reference, str(i), (centre[0] + 7, centre[1] + 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, colour, 1)
    cv2.imwrite(CHECK_PHOTO, reference)


def open_camera(number):
    camera = cv2.VideoCapture(number)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    if not camera.isOpened():
        raise RuntimeError("no camera number {}".format(number))
    return camera


def preview(number):
    """Live view, to choose the camera and line it up. n: next camera, q: quit."""
    while True:
        camera = open_camera(number)
        print("Camera {} (n for the next camera, q to quit)".format(number))
        key = None
        while key not in ("n", "q"):
            ok, frame = camera.read()
            if ok:
                cv2.imshow("Ellie D camera", frame)
            key = chr(cv2.waitKey(30) & 0xFF)
        camera.release()
        if key == "q":
            cv2.destroyAllWindows()
            print("Map with: --camera {}".format(number))
            return
        number = (number + 1) % 4


def photo_file(name):
    return os.path.join(PHOTOS, name + ".jpg")


def capture(number, host, folder):
    """Take every photo the map needs and save them in PHOTOS."""
    os.makedirs(PHOTOS, exist_ok=True)
    camera = open_camera(number)
    tree = Tree(host, folder)
    try:
        for name in ["off", "all"] + [str(i) for i in range(LED_COUNT)]:
            tree.show(name)
            cv2.imwrite(photo_file(name), photo(camera))
            print("Photo:", name, end="\r", flush=True)
    finally:
        tree.close()
        camera.release()
    print()


def analyse():
    """Make the map from the saved photos."""
    dark = cv2.cvtColor(cv2.imread(photo_file("off")), cv2.COLOR_BGR2GRAY)
    reference = cv2.imread(photo_file("all"))
    tree_area = find_tree(reference, dark)
    cv2.imwrite(TREE_PHOTO, cv2.bitwise_and(reference, reference, mask=tree_area))

    pixels = []
    for i in range(LED_COUNT):
        where, brightest = find_led(cv2.imread(photo_file(str(i))), dark, tree_area)
        seen = brightest >= MIN_BRIGHTER
        pixels.append(where if seen else None)
        print("LED {:3}: {} brighter by {:3.0f}{}".format(i, where, brightest, "" if seen else "  (not seen)"))

    guessed = [i for i, p in enumerate(pixels) if p is None]
    filled = fill_gaps(pixels)
    write_map(to_positions(filled), guessed)
    save_check_photo(reference, filled, guessed)
    print("Saw {} of {} LEDs. Wrote {} and {}".format(
        LED_COUNT - len(guessed), LED_COUNT, MAP_FILE, CHECK_PHOTO))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="live view to line up the camera")
    parser.add_argument("--camera", type=int, default=0, help="camera number (see --preview)")
    parser.add_argument("--host", default="xmaslights.local", help="the Pi, as ssh knows it")
    parser.add_argument("--folder", default="ellied", help="Ellie D's checkout on the Pi")
    parser.add_argument("--again", action="store_true", help="make the map again from the saved photos")
    args = parser.parse_args()

    if args.preview:
        preview(args.camera)
    else:
        if not args.again:
            capture(args.camera, args.host, args.folder)
        analyse()
