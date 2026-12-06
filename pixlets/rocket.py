from random import randint, random, choice

# Rocket used to move and fade once per frame. These match how it looked on
# the tree at the 107 fps measured on the Pi 3: 0.5 LEDs per frame, and each LED
# had a 5 in 11 chance of fading each frame.
ROCKET_SPEED = 53.5      # LEDs per second
FADES_PER_SECOND = 48.6  # average fade steps per LED per second

# The burst: sparks shoot down from the top, slow down like real fireworks,
# then drift down and crackle as they fade
DRAG = 2.5               # how quickly sparks lose their speed
GRAVITY = 8              # then pull them gently down, in LEDs per second per second
FLASH_TIME = 0.12        # seconds of white flash where the rocket bursts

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

            # Brief white flash where the rocket burst
            if self.explosion_time < FLASH_TIME:
                for j in range(Fs - 4, Fs):
                    self.led_array[j] = [255, 255, 255]

            # Update and draw explosion particles
            for particle in self.explosion_particles:
                particle['velocity'] -= particle['velocity'] * DRAG * dt + GRAVITY * dt
                particle['position'] += particle['velocity'] * dt
                particle['life'] -= dt

                pos = int(particle['position'])
                if particle['life'] > 0 and 0 <= pos < Fs:
                    brightness = min(1, particle['life'])

                    # Crackle as they burn out
                    if particle['life'] < 0.5 and random() < 0.3:
                        brightness *= 0.3

                    # Blend with what's there, so overlapping sparks don't fight
                    r, g, b = self.led_array[pos]
                    self.led_array[pos] = [
                        max(int(r), int(particle['color'][0] * brightness)),
                        max(int(g), int(particle['color'][1] * brightness)),
                        max(int(b), int(particle['color'][2] * brightness))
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

            # Check if rocket reached the top - trigger explosion
            if self.i >= Fs:
                self.explosion_active = True
                self.explosion_time = 0
                self.i = 0

                # Sparks shoot down from the top, in this burst's colours
                palette = choice(burst_palettes)
                for _ in range(60):
                    self.explosion_particles.append({
                        'position': float(Fs - 1),
                        'velocity': -(random() * 130 + 20),
                        'life': random() * 1.0 + 1.0,
                        'color': choice(palette)
                    })
