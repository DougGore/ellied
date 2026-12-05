from random import random
from math import sin

# The flicker noise used to change once per frame. It now changes at a fixed rate,
# the 107 fps measured on the Pi 3, whatever the frame rate.
NOISE_STEPS_PER_SECOND = 107

class FestiveFire:
    FX_NAME = "Festive Fire"
    FX_DESC = "Warm flickering fire glow with cozy orange and red tones"

    def __init__(self, led_array):
        self.led_array = led_array
        self.num_leds = len(led_array)
        
        # Random noise for realistic flickering
        self.noise = [random() for _ in range(self.num_leds)]
        self.noise_timer = 0

    def render(self, inputs):
        """
        Creates a cozy fireplace effect with warm flickering orange, red, and yellow tones.
        The fire effect is stronger toward the bottom (warmer hearth) and dims toward the top.
        """
        t = inputs["time"]
        
        # Update noise for flickering effect
        self.noise_timer += inputs["time_delta"]
        while self.noise_timer >= 1 / NOISE_STEPS_PER_SECOND:
            self.noise_timer -= 1 / NOISE_STEPS_PER_SECOND
            for i in range(self.num_leds):
                self.noise[i] += (random() - 0.5) * 0.15
                self.noise[i] = max(0, min(1, self.noise[i]))
        
        for i in range(self.num_leds):
            # Position along tree - top has higher index
            # Fire is stronger at bottom, dims toward top
            height_factor = (i / self.num_leds) ** 0.8
            
            # Create multiple frequency flickering
            flicker1 = sin(t * 1.2 + i * 0.1) * 0.5 + 0.5
            flicker2 = sin(t * 3.7 + i * 0.05) * 0.5 + 0.5
            flicker3 = self.noise[i]
            
            # Combine flickering components
            overall_flicker = (flicker1 * 0.4 + flicker2 * 0.35 + flicker3 * 0.25)
            
            # Base intensity decreases toward top of tree
            base_intensity = 200 * (1 - height_factor)
            intensity = base_intensity * overall_flicker
            
            # Fire colors - orange/red/yellow with variation
            # More red at bottom, more yellow at top
            red = int(intensity * (1 - height_factor * 0.3))
            green = int(intensity * 0.4 * (1 - height_factor * 0.2))
            blue = int(intensity * 0.1)
            
            self.led_array[i] = [
                min(255, red),
                min(255, green),
                min(255, blue)
            ]
