# Ellie D on a Raspberry Pi Pico

The Pico runs the same `ellied.py`, `pixlets/` and loader as the tree, with its own
settings in `config/pico.py` and the APA102 driver in `strips/apa102.py`.
`main.py` here starts it at power-up.

## Deploying

With MicroPython on the Pico and the Pico plugged in over USB:

```sh
./deploy_pico.sh     # copies the shared code, pixlets and Pico config, then restarts
mpremote             # watch its output (Ctrl-] to leave)
```

Before deploying, check that pixlet changes run under MicroPython with
`micropython check_pixlets.py` (`brew install micropython`).

## Wiring

- **Power the strip from its own 5V supply**, not from the Pico's 3.3V pin. Each LED can
  draw up to 60mA at full white.
- **Connect the grounds**: the Pico's GND, the strip's GND and the supply's GND.
- GP18 (SPI0 SCK) to the strip's CLK, and GP19 (SPI0 TX) to its DATA.
- The Pico's signals are 3.3V. A 5V APA102 only guarantees reading 3.5V and above, so a
  level shifter such as a 74AHCT125 makes it reliable. Without one, keep `SPI_BAUDRATE`
  low in `config/pico.py`.

## If the strip is unstable

- Flicker, random colours or garbage towards the end of the strip usually means signal
  levels, long wires or power, rather than the code. Try a lower `SPI_BAUDRATE`, shorter
  wires, a level shifter, and check the shared ground.
- Many strips sold as APA102 are actually SK9822 clones. `strips/apa102.py` sends the
  extra reset frame those need.
- Colours in the wrong order? The driver sends blue, green, red, the usual APA102 order.

## Hardware tests

- `blink.py`: a standalone APA102 test with its own small driver.
- `spi_test.py`: writes one raw frame (100 LEDs, full white) over SPI1 on GP10/GP11.
  Careful: full white on a long strip draws a lot of current.
