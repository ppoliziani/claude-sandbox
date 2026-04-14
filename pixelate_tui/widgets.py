"""Custom widgets for pixelate_tui.

Textual 8.x removed the built-in Slider widget, so we supply our own.
The public API mirrors the removed widget: a ``value`` reactive and a
``Slider.Changed`` message – so the rest of the app doesn't need to know
the difference.
"""

from __future__ import annotations

from textual.app import RenderResult
from textual.events import MouseDown, MouseMove
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget


class Slider(Widget):
    """A horizontal mouse-driven slider.

    Attributes
    ----------
    min:    Minimum value (inclusive).
    max:    Maximum value (inclusive).
    value:  Current integer value.
    """

    DEFAULT_CSS = """
    Slider {
        height: 1;
        background: $panel;
    }
    """

    class Changed(Message):
        """Posted when the slider value changes."""

        def __init__(self, slider: "Slider", value: int) -> None:
            super().__init__()
            self.slider = slider
            self.value = value

        @property
        def control(self) -> "Slider":
            return self.slider

    value: reactive[int] = reactive(10, init=False)

    def __init__(
        self,
        min: int = 1,
        max: int = 100,
        value: int = 10,
        *args,
        **kwargs,
    ) -> None:
        # Clamp before shadowing builtins with instance attributes
        clamped = value if value >= min else min
        clamped = clamped if clamped <= max else max
        super().__init__(*args, **kwargs)
        self.min = min
        self.max = max
        self._value = clamped
        self.value = clamped

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(self) -> RenderResult:
        width = self.size.width or 20
        ratio = (self.value - self.min) / max(self.max - self.min, 1)
        filled = round(ratio * (width - 1))

        track = "─" * filled + "●" + "─" * (width - filled - 1)
        return track

    # ------------------------------------------------------------------
    # Mouse interaction
    # ------------------------------------------------------------------

    def _value_from_x(self, x: int) -> int:
        width = self.size.width or 1
        ratio = x / max(width - 1, 1)
        return round(self.min + ratio * (self.max - self.min))

    def _clamp(self, v: int) -> int:
        if v < self.min:
            return self.min
        if v > self.max:
            return self.max
        return v

    def on_mouse_down(self, event: MouseDown) -> None:
        new_val = self._clamp(self._value_from_x(event.x))
        if new_val != self.value:
            self.value = new_val

    def on_mouse_move(self, event: MouseMove) -> None:
        if event.button != 0:
            new_val = self._clamp(self._value_from_x(event.x))
            if new_val != self.value:
                self.value = new_val

    # ------------------------------------------------------------------
    # Reactive watcher
    # ------------------------------------------------------------------

    def watch_value(self, new_value: int) -> None:
        self._value = new_value
        self.post_message(self.Changed(self, new_value))
        self.refresh()
