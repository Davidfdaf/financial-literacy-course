"""Test stand-in for ipywidgets: widgets hold a .value; interactive_output just calls
the function once with the current values (so headless runs draw every chart)."""
class _W:
    def __init__(self, value=None, *a, **kw):
        self.value = kw.get("value", value)
        if self.value is None and "options" in kw:
            o = kw["options"][0]
            self.value = o[1] if isinstance(o, tuple) else o
    def observe(self, *a, **kw): pass
    def _repr_html_(self): return ""
FloatSlider = IntSlider = Dropdown = Checkbox = HTML = Label = ToggleButtons = _W
class VBox(_W):
    def __init__(self, children=(), **kw): self.children = children; self.value = None
HBox = VBox
class Layout:
    def __init__(self, **kw): pass
def interactive_output(f, controls):
    f(**{k: c.value for k, c in controls.items()})
    return VBox()
