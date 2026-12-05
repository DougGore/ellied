from math import sin
from random import random, randint

class FallingSnow:
    FX_NAME = "Falling Snow"
    FX_DESC = "Cool blue and white snowflakes cascading down the tree"

    def __init__(self, led_array):
        self.led_array = led_array
        self.num_leds = len(led_array)
        
        # Initialize snowflakes - store position and brightness
        self.snowflakes = []
        self.spawn_rate = 4.7  # snowflakes per second (3% per frame at the 157 fps measured on the Pi)
        
        for index in range(self.num_leds):
            self.led_array[index] = [0, 0, 0]

    def render(self, inputs):
        """
        Creates a falling snow effect that cascades down from top (high LED indices) to bottom.
        Snowflakes have a cool blue-white glow with twinkling.
        """
        t = inputs["time_delta"]
        
        # Spawn new snowflakes randomly
        if random() < self.spawn_rate * t:
            brightness = randint(180, 255)
            self.snowflakes.append({
                'position': self.num_leds - 1,  # Start at top
                'brightness': brightness,
                'speed': random() * 8 + 5,  # LEDs per second
                'twinkle_phase': random() * 6.28,
                'twinkle_speed': random() * 2 + 1
            })
        
        # Clear the array
        for i in range(self.num_leds):
            self.led_array[i] = [0, 0, 0]
        
        # Update and render snowflakes
        snowflakes_to_remove = []
        for idx, snowflake in enumerate(self.snowflakes):
            # Update position (falling down) - multiply by time_delta for smooth motion
            snowflake['position'] -= snowflake['speed'] * t
            snowflake['twinkle_phase'] += t * snowflake['twinkle_speed']
            
            # Remove if fallen off bottom
            if snowflake['position'] < 0:
                snowflakes_to_remove.append(idx)
                continue
            
            # Twinkle effect - gentle pulsing
            twinkle = abs(sin(snowflake['twinkle_phase'])) * 0.4 + 0.6
            brightness = int(snowflake['brightness'] * twinkle)
            
            # Cool blue-white color
            led_index = int(snowflake['position'])
            if 0 <= led_index < self.num_leds:
                self.led_array[led_index] = [
                    int(brightness * 0.8),   # Slight red for white
                    int(brightness * 0.95),  # More green
                    brightness                # Full blue for cool tone
                ]
        
        # Remove fallen snowflakes
        for idx in reversed(snowflakes_to_remove):
            self.snowflakes.pop(idx)
