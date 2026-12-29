from math import sin

class SantasSleigh:
    FX_NAME = "Santa's Sleigh"
    FX_DESC = "Santa and his reindeer traveling up the Christmas tree"

    def __init__(self, led_array):
        self.led_array = led_array
        self.num_leds = len(led_array)
        
        # Initialize with dark
        for index in range(self.num_leds):
            self.led_array[index] = [0, 0, 0]

    def render(self, inputs):
        """
        Creates a sleigh effect with Santa (bright red) and 8 reindeer (golden brown)
        traveling up the spiral. Leaves a fading magical dust trail behind.
        """
        t = inputs["time"]
        
        # Clear array
        for i in range(self.num_leds):
            self.led_array[i] = [0, 0, 0]
        
        # Sleigh travels up the tree, looping smoothly
        # Speed in LEDs per second
        speed = 12
        sleigh_position = (t * speed) % self.num_leds
        
        # Reindeer parameters
        reindeer_count = 8
        reindeer_spacing = 6  # LEDs between each reindeer
        santa_sleigh_length = 8  # Length of the sleigh/Santa
        
        # Draw reindeer (in front, going up)
        for r in range(reindeer_count):
            # Position of this reindeer
            reindeer_pos = sleigh_position + (reindeer_count - r) * reindeer_spacing
            reindeer_pos = reindeer_pos % self.num_leds
            
            # Each reindeer is 2 LEDs wide
            for offset in range(2):
                led_idx = int(reindeer_pos + offset) % self.num_leds
                
                # Rudolph (leading reindeer, r=0) has a bright red nose
                if r == 0 and offset == 1:
                    self.led_array[led_idx] = [255, 0, 0]  # Bright red nose
                else:
                    # Gold for reindeer (brown just looks like dim orange on LEDs),
                    # brighter toward the front
                    brightness = 255 - (r * 15)  # Fade back
                    self.led_array[led_idx] = [
                        brightness,              # Red component
                        int(brightness * 0.6),   # Green component (gold)
                        int(brightness * 0.1)    # Minimal blue
                    ]
        
        # Draw Santa's sleigh (bright red, in the back)
        for i in range(santa_sleigh_length):
            pos = (sleigh_position - i) % self.num_leds
            led_idx = int(pos)
            
            # Bright red sleigh
            brightness = 255
            self.led_array[led_idx] = [
                brightness,  # Red
                int(brightness * 0.1),  # Slight green
                int(brightness * 0.1)   # Slight blue
            ]
        
        # Add magical sparkle dust trail behind. The dust stays on the LED where it
        # fell and fades there: if it moved with the sleigh, every LED would jump
        # to a different speck's brightness each time the sleigh moved on
        trail_length = 20
        for i in range(trail_length):
            led_idx = (int(sleigh_position) - santa_sleigh_length - i) % self.num_leds

            # Fade smoothly as the sleigh moves away, even between LEDs
            distance = i + sleigh_position % 1
            fade = 1 - distance / trail_length

            # Warm white, nearly dark between short bright glints so the dust stands
            # out from the solid sleigh. Each LED has its own speed and strength
            wave = (1 + sin(t * (8 + led_idx % 7) + led_idx * 2.4)) / 2
            strength = 0.4 + 0.6 * (led_idx * 2 % 5) / 4
            sparkle = strength * (0.05 + 0.95 * wave ** 3)
            brightness = int(255 * sparkle * fade)
            
            # Blend with existing color (magic dust sparkles)
            r, g, b = self.led_array[led_idx]
            self.led_array[led_idx] = [
                min(255, int(r) + brightness),
                min(255, int(g) + int(brightness * 0.85)),
                min(255, int(b) + int(brightness * 0.6))
            ]
