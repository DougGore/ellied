#!/bin/sh
# Copy Ellie D onto a Pico plugged in over USB, then restart it.
# Needs mpremote (pipx install mpremote) and MicroPython already on the Pico.
set -e
cd "$(dirname "$0")"

# Start from empty folders so deleted pixlets don't linger on the Pico
for folder in pixlets config strips; do
    mpremote rm -r :$folder 2>/dev/null || true
    mpremote mkdir :$folder
done

mpremote cp ellied.py clock.py layout.py pixlet_manager.py :
mpremote cp pixlets/*.py :pixlets/
mpremote cp config/__init__.py config/pico.py :config/
mpremote cp strips/__init__.py strips/apa102.py :strips/
mpremote cp pico/main.py :main.py

mpremote reset
echo "Deployed. Watch it with: mpremote"
