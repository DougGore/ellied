import numpy as np
from random import randint, random

class Rocket:
    FX_NAME = "Rocket"
    FX_DESC = "Rocket with firework explosion"

    def __init__(self, led_array):
        self.led_array = led_array
        self.red = 255
        self.green = 0
        self.blue = 255
        self.meteorSize = 20
        self.meteorTrailDecay = 64
        self.meteorRandomDecay = True
        self.i = 0
        self.explosion_active = False
        self.explosion_time = 0
        self.explosion_particles = []

        for i in range (len(self.led_array)):
            self.led_array[0]

    def fadeToBlack(self, ledNo, fadeValue):
        r, g, b = self.led_array[ledNo]
        
        # Convert to Python int to avoid numpy overflow
        r = int(r)
        g = int(g)
        b = int(b)

        r = max(0, r - int(r * fadeValue / 256))
        g = max(0, g - int(g * fadeValue / 256))
        b = max(0, b - int(b * fadeValue / 256))

        self.led_array[ledNo] = [r, g, b]

    def render(self, inputs):
        """Draw rocket with explosion at the top."""

        Fs = len(self.led_array)
            
        # fade brightness all LEDs one step
        for j in range(Fs):
            if (not self.meteorRandomDecay) or (randint(0, 10) > 5):
                self.fadeToBlack(j, self.meteorTrailDecay)
        
        # Handle explosion
        if self.explosion_active:
            self.explosion_time += inputs.get("time_delta", 0.016)
            
            # Update and draw explosion particles
            particles_to_remove = []
            for idx, particle in enumerate(self.explosion_particles):
                # Update position
                particle['position'] += particle['velocity'] * inputs.get("time_delta", 0.016)
                particle['life'] -= inputs.get("time_delta", 0.016) * 0.8  # Slower fade
                
                if particle['life'] <= 0:
                    particles_to_remove.append(idx)
                    continue
                
                pos = int(particle['position'])
                # Clamp to LED strip bounds
                if 0 <= pos < Fs:
                    brightness = particle['life']
                    
                    self.led_array[pos] = [
                        int(particle['color'][0] * brightness),
                        int(particle['color'][1] * brightness),
                        int(particle['color'][2] * brightness)
                    ]
            
            # Remove dead particles
            for idx in reversed(particles_to_remove):
                self.explosion_particles.pop(idx)
            
            # End explosion after 3 seconds
            if self.explosion_time > 3.0:
                self.explosion_active = False
                self.explosion_time = 0
                self.explosion_particles = []
        
        else:
            # draw meteor at half speed (increment by 0.5 instead of 1)
            for j in range(self.meteorSize):
                if (self.i - j < Fs) and (self.i - j >= 0):
                    self.led_array[int(self.i - j)] = [self.red, self.green, self.blue]

            self.i += 0.5

            # Check if rocket reached the top - trigger explosion
            if self.i >= Fs:
                self.explosion_active = True
                self.explosion_time = 0
                self.i = 0
                
                # Create explosion particles at the top
                explosion_center = Fs - 1
                for _ in range(100):
                    # Spread downward from the top
                    direction = -1 * random()  # Only downward (0 to -1)
                    speed = random() * 80 + 40  # Fast spread downward
                    
                    color_choice = randint(0, 4)
                    if color_choice == 0:
                        color = [255, 100, 0]  # Orange
                    elif color_choice == 1:
                        color = [255, 255, 0]  # Yellow
                    elif color_choice == 2:
                        color = [255, 0, 0]    # Red
                    elif color_choice == 3:
                        color = [255, 150, 0]  # Gold
                    else:
                        color = [255, 255, 255]  # White sparkle
                    
                    self.explosion_particles.append({
                        'position': float(explosion_center),
                        'velocity': direction * speed,
                        'life': 1.0,
                        'color': color
                    })
            
        # Don't update particles here - handled in explosion block above

