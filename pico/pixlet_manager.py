try:
    import importlib
    import pkgutil
    import inspect
    HAVE_IMPORTLIB = True
except Exception:
    import uos
    HAVE_IMPORTLIB = False

try:
    from itertools import cycle
except Exception:
    # Minimal fallback for itertools.cycle
    def cycle(iterable):
        saved = list(iterable)
        if not saved:
            while True:
                yield from []
        i = 0
        L = len(saved)
        while True:
            yield saved[i % L]
            i += 1


class PixletManager:
    """ Load and manage pixlet effects
    """
    def __init__(self, path="pixlets"):
        """ Initial pixel

        Args:
            path (str, optional): [description]. Defaults to "pixlets".
        """
        self.pixlet_list = {}
        py_path = path.replace("/", ".")

        if HAVE_IMPORTLIB:
            for (a, module, c) in pkgutil.iter_modules([path]):
                # a: path, module: name, c: ispkg
                if c is False:
                    try:
                        pixlet_class = self.import_pixlet("{}.{}".format(py_path, module))
                        self.pixlet_list[module] = pixlet_class
                    except Exception as e:
                        print("Failed to import pixlet {}: {}".format(module, e))
        else:
            # MicroPython-friendly discovery: list .py files in directory
            try:
                files = [f for f in uos.listdir(path) if f.endswith('.py') and not f.startswith('_')]
            except Exception:
                files = []

            for f in files:
                module = f[:-3]
                reference = "{}.{}".format(py_path, module)
                try:
                    pixlet_class = self.import_pixlet(reference)
                    if pixlet_class:
                        self.pixlet_list[module] = pixlet_class
                except Exception as e:
                    print("Failed to import pixlet {}: {}".format(reference, e))

        self.pixlet_iter = cycle(self.pixlet_list.values())

    def import_pixlet(self, reference):
        """Import a module and return its first class.

        Uses `importlib` + `inspect` when available, otherwise falls back to
        `__import__` and scanning the module dict for objects of type `type`.
        """
        if HAVE_IMPORTLIB:
            pixlet_module = importlib.import_module(reference)
            pixlet_classlist = inspect.getmembers(pixlet_module, inspect.isclass)
            # Get first class
            return pixlet_classlist[0][1]
        else:
            # use __import__ with fromlist so we get the submodule
            parts = reference.split('.')
            try:
                # Some MicroPython builds don't accept keyword args for __import__
                pixlet_module = __import__(reference, None, None, ['*'])
            except Exception:
                # fallback: import top-level and traverse
                import sys

                # Try importing the top-level package and traverse attributes
                pixlet_module = __import__(parts[0])
                acc = parts[0]
                for p in parts[1:]:
                    acc = acc + "." + p
                    # If the attribute exists on the module, use it
                    if hasattr(pixlet_module, p):
                        pixlet_module = getattr(pixlet_module, p)
                    else:
                        # If the accumulated path is already in sys.modules, use that
                        if acc in sys.modules:
                            pixlet_module = sys.modules[acc]
                        else:
                            # As a last resort, try importing the accumulated path
                            try:
                                pixlet_module = __import__(acc, None, None, ['*'])
                            except Exception:
                                raise

            # Find first class in module dict or attributes
            module_dict = getattr(pixlet_module, '__dict__', None)
            if module_dict:
                items = list(module_dict.items())
            else:
                items = list((name, getattr(pixlet_module, name)) for name in dir(pixlet_module))

            for name, val in items:
                try:
                    if isinstance(val, type):
                        return val
                except Exception:
                    continue

            raise ImportError("No class found in pixlet module {}".format(reference))

    def next_pixlet(self):
        return next(self.pixlet_iter)

    def get_pixlet(self, name):
        return self.pixlet_list[name]
