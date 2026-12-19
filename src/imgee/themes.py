# imgee.themes: a theme list (ImGee's Charcoal, Rusty and Paper Light, and Dear ImGui's
# own), by index, and SharedTheme. ImGee's own theme functions are imgee.style_colors_charcoal(),
# imgee.style_colors_rusty(), imgee.style_colors_paper_light() and imgee.apply_default_theme().
#
#     from imgee import themes
#     themes.apply_theme(themes.THEME_NAMES.index("Paper Light"))
#
# One theme for all of a plugin's windows:
#     self.theme = themes.SharedTheme()            # owned by YOUR plugin
#     win = xp_imgui.Window(..., theme=self.theme) # each window follows it
#     self.theme.set(1)                            # every window, on its next frame
from typing import Any

from imgui_bundle import imgui as _imgui_mod

from . import _imgee

THEME_NAMES = ["Charcoal (Default)", "Rusty (Aviation)", "ImGui Dark", "ImGui Classic", "ImGui Light", "Paper Light"]
THEME_TIPS = [
    "**Charcoal (Default)**\nSleek modern slate/graphite flight deck palette.",
    "**Rusty (Aviation)**\nWarm aviation bronze & terracotta palette (ABC classic).",
    "**ImGui Dark**\nStock Dear ImGui dark gray color scheme.",
    "**ImGui Classic**\nLegacy Dear ImGui purplish-blue color scheme.",
    "**ImGui Light**\nHigh-contrast light daytime color scheme.",
    "**Paper Light**\nImGee's warm, low-glare paper palette for daytime reading.",
]
_APPLY = [
    lambda: _imgee.style_colors_charcoal(),
    lambda: _imgee.style_colors_rusty(),
    lambda: _imgui_mod.style_colors_dark(),
    lambda: _imgui_mod.style_colors_classic(),
    lambda: _imgui_mod.style_colors_light(),
    lambda: _imgee.style_colors_paper_light(),
]


def apply_theme(idx: int, /) -> None:
    """Apply THEME_NAMES[idx] to the current ImGui context (a negative index counts from the end)."""
    _APPLY[idx]()


class SharedTheme:
    """A theme choice shared by a group of windows (typically all of one plugin's). Pass it as
    Window(theme=...) and the window applies the current choice before a frame whenever it has
    changed; set() from any of them changes them all. Without theme=, call follow() at the start of
    a draw callback. theme: an index into THEME_NAMES, or a callable that styles the current context."""

    def __init__(self, theme: Any = 0) -> None:
        self._theme = theme
        self._generation = 0
        self._applied: dict = {}          # ImGui context -> generation last applied there

    def set(self, theme: Any) -> None:
        if theme != self._theme:
            self._theme = theme
            self._generation += 1

    def get(self) -> Any:
        return self._theme

    @property
    def index(self) -> int:
        """The THEME_NAMES index, or -1 when the theme is a callable."""
        return self._theme if isinstance(self._theme, int) else -1

    def follow(self) -> None:
        ctx = _imgui_mod.get_current_context()
        if self._applied.get(ctx) == self._generation:
            return
        if callable(self._theme):
            self._theme()
        else:
            apply_theme(self._theme)
        self._applied[ctx] = self._generation

    def forget(self, ctx: Any = None) -> None:
        """Drop a window (its ImGui context) from the bookkeeping; the host does this on delete."""
        self._applied.pop(ctx if ctx is not None else _imgui_mod.get_current_context(), None)
