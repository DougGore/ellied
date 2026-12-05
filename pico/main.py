# Runs on the Pico at power-up: the shared Ellie D loop with the Pico's settings.
import ellied
from config import pico

ellied.run(pico, fx_time=60)
