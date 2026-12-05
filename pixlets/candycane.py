import numpy as np
from math import sin

class CandyCane:
    FX_NAME = "Candy Cane Spiral"
    FX_DESC = "Rotating red and white spiral candy cane around the tree"

    def __init__(self, led_array):
        self.led_array = led_array
        self.num_leds = len(led_array)

    def render(self, inputs):
        """
        Creates a candy cane effect with red and white bands rotating up the spiral.
        The bands rotate as they progress up the tree, creating a mesmerizing spiral.
        """
        t = inputs["time"]
        
        # Rotation speed
        rotation_speed = 0.5
        
        # Stripe width - narrower for more stripes
        stripe_width = 8
        
        for i in range(self.num_leds):
            # Create the rotating spiral effect
            # The offset rotates based on time, creating the spiral motion
            rotation_offset = (t * rotation_speed * 10) % (stripe_width * 2)
            
            # Position along the spiral
            spiral_position = (i + rotation_offset) % (stripe_width * 2)
            
            # Alternate red and white
            if spiral_position < stripe_width:
                # Red band
                self.led_array[i] = [255, 0, 0]
            else:
                # White band
                self.led_array[i] = [255, 255, 255]
