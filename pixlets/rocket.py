from random import randint, random, choice

# Rocket used to move and fade once per frame. These match how it looked on
# the tree at the 107 fps measured on the Pi 3: 0.5 LEDs per frame, and each LED
# had a 5 in 11 chance of fading each frame.
ROCKET_SPEED = 53.5      # LEDs per second
FADES_PER_SECOND = 48.6  # average fade steps per LED per second

GRAVITY = 30             # pulls burst particles back down, in LEDs per second per second

# Each burst picks one of these
burst_palettes = [
    [[255, 100, 0], [255, 255, 0], [255, 0, 0], [255, 150, 0], [255, 255, 255]],   # Gold and orange
    [[255, 0, 0], [0, 255, 0], [255, 255, 255]],                                     # Christmas
    [[0, 80, 255], [0, 200, 255], [255, 255, 255]],                                  # Ice blue
    [[255, 0, 0], [255, 255, 0], [0, 255, 0], [0, 0, 255], [255, 0, 255]],           # Rainbow
]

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
        self.burst_height = self.pick_burst_height()
        self.explosion_active = False
        self.explosion_time = 0
        self.explosion_particles = []

    def fadeToBlack(self, ledNo, fadeValue):
        r, g, b = self.led_array[ledNo]
        
        r = int(r)
        g = int(g)
        b = int(b)

        r = max(0, r - int(r * fadeValue / 256))
        g = max(0, g - int(g * fadeValue / 256))
        b = max(0, b - int(b * fadeValue / 256))

        self.led_array[ledNo] = [r, g, b]

    def pick_burst_height(self):
        """Somewhere in the top half of the strip."""
        Fs = len(self.led_array)
        return randint(Fs // 2, Fs - 1)

    def render(self, inputs):
        """Draw rocket climbing, then bursting into fireworks."""

        Fs = len(self.led_array)
        dt = inputs["time_delta"]

        # fade brightness all LEDs one step, randomly so the trail sparkles
        fade_chance = FADES_PER_SECOND * dt
        for j in range(Fs):
            if (not self.meteorRandomDecay) or (random() < fade_chance):
                self.fadeToBlack(j, self.meteorTrailDecay)
        
        # Handle explosion
        if self.explosion_active:
            self.explosion_time += dt

            # Update and draw explosion particles
            for particle in self.explosion_particles:
                particle['velocity'] -= GRAVITY * dt
                particle['position'] += particle['velocity'] * dt
                particle['life'] -= dt

                pos = int(particle['position'])
                if particle['life'] > 0 and 0 <= pos < Fs:
                    brightness = min(1, particle['life'])
                    self.led_array[pos] = [
                        int(particle['color'][0] * brightness),
                        int(particle['color'][1] * brightness),
                        int(particle['color'][2] * brightness)
                    ]

            # Remove burnt out particles
            self.explosion_particles = [p for p in self.explosion_particles if p['life'] > 0]

            # Launch the next rocket shortly after the last spark dies
            if not self.explosion_particles and self.explosion_time > 0.3:
                self.explosion_active = False

        else:
            # draw meteor
            for j in range(self.meteorSize):
                if (self.i - j < Fs) and (self.i - j >= 0):
                    self.led_array[int(self.i - j)] = [self.red, self.green, self.blue]

            self.i += ROCKET_SPEED * dt

            # Check if rocket reached its burst height - trigger explosion
            if self.i >= self.burst_height:
                self.explosion_active = True
                self.explosion_time = 0
                explosion_center = self.i
                self.i = 0
                self.burst_height = self.pick_burst_height()

                # Sparks fly both up and down, then fall
                palette = choice(burst_palettes)
                for _ in range(80):
                    direction = 1 if random() < 0.5 else -1
                    self.explosion_particles.append({
                        'position': float(explosion_center),
                        'velocity': direction * (random() * 50 + 10),
                        'life': random() * 0.8 + 0.8,
                        'color': choice(palette)
                    })
