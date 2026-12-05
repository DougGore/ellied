import numpy as np
from math import sin, cos, pi

class Aurora:
    FX_NAME = "Aurora Borealis"
    FX_DESC = "Simulates the northern lights with flowing colors"

    def __init__(self, led_array):
        self.led_array = led_array
        self.num_leds = len(led_array)
        
        # Initialize with dark colors
        for index in range(self.num_leds):
            self.led_array[index] = [0, 0, 0]

    def render(self, inputs):
        """
        Creates an aurora borealis effect with flowing waves of green and purple.
        Uses Perlin-like noise simulation with sine waves.
        """
        t = inputs["time"]
        
        # Create multiple wave layers with different frequencies
        wave1_freq = 0.3
        wave2_freq = 0.15
        wave3_freq = 0.08
        
        for i in range(self.num_leds):
            # Normalize position (0 to 1)
            pos = i / self.num_leds
            
            # Create multiple sine waves that combine for a natural flow
            wave1 = sin(pos * pi * 2 + t * wave1_freq) * 0.5 + 0.5
            wave2 = sin(pos * pi + t * wave2_freq + 1.5) * 0.5 + 0.5
            wave3 = cos(pos * pi * 3 + t * wave3_freq + 3) * 0.5 + 0.5
            
            # Combine waves
            combined = (wave1 * 0.4 + wave2 * 0.35 + wave3 * 0.25)
            
            # Create aurora colors - primarily greens and magentas
            # Northern lights typically display green (dominant) and red/magenta
            green_intensity = int(combined * 200 + 55)
            
            # Add some red/magenta component that flows differently
            red_wave = sin(pos * pi * 2 + t * 0.2 + 2) * 0.5 + 0.5
            red_intensity = int(red_wave * 100 + 30)
            
            # Blue component for some purple hues
            blue_wave = sin(pos * pi + t * 0.25 + 4) * 0.5 + 0.5
            blue_intensity = int(blue_wave * 150 + 30)
            
            # Ensure values are in valid range
            self.led_array[i] = [
                min(255, red_intensity),
                min(255, green_intensity),
                min(255, blue_intensity)
            ]
