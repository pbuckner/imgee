# Type stub for imgee.themes: XPPython3's additions (themes.py). ImGee's own theme
# functions are imgee.style_colors_charcoal() / _rusty() / _paper_light() and imgee.apply_default_theme().
from typing import Any, Callable, Union

THEME_NAMES: list[str]          # Charcoal, Rusty, ImGui Dark, ImGui Classic, ImGui Light, Paper Light
THEME_TIPS: list[str]

def apply_theme(idx: int, /) -> None:
    """Apply THEME_NAMES[idx] to the current ImGui context (a negative index counts from the end)."""

_Theme = Union[int, Callable[[], Any]]

class SharedTheme:
    _theme: _Theme
    _generation: int
    _applied: dict[Any, int]
    def __init__(self, theme: _Theme = 0) -> None: ...
    def set(self, theme: _Theme) -> None: ...
    def get(self) -> _Theme: ...
    @property
    def index(self) -> int: ...
    def follow(self) -> None: ...
    def forget(self, ctx: Any = None) -> None: ...
