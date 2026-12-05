import os

class PixletManager:
    """Find the pixlets in a folder and load each one when it's needed.

    Works under both CPython and MicroPython.
    """
    def __init__(self, path="pixlets"):
        self.path = path
        # Skip __init__.py, and hidden files like the ._name.py ones macOS leaves behind
        self.names = sorted(f[:-3] for f in os.listdir(path)
                            if f.endswith(".py") and f[0] not in "_.")
        self.index = -1

    def get_pixlet(self, name):
        """Import a pixlet by module name and return its effect class, or None."""
        if name not in self.names:
            return None

        module = __import__(self.path.replace("/", ".") + "." + name, None, None, ["x"])

        # The effect is the class with a render method
        for value in module.__dict__.values():
            if isinstance(value, type) and hasattr(value, "render"):
                return value

        return None

    def next_pixlet(self):
        """The next pixlet in the folder, going round in alphabetical order."""
        self.index = (self.index + 1) % len(self.names)
        return self.get_pixlet(self.names[self.index])
