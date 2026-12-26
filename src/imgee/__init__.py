# ImGee (https://github.com/slgoldberg/ImGee) for Python, drawing in imgui_bundle's windows.
#
#     from imgui_bundle import imgui
#     import imgee
#     changed, gain = imgee.slider("Gain", gain, 0.0, 1.0, v_default=0.5)
#     imgee.markdown.text("**Bold** and *italic*")
#
# Everything is in one namespace (C++ ImGui::Knob is imgee.knob), except imgee.timed_tooltip and
# imgee.markdown (also imgee.md). ImGee's per-context state is dropped when the context is destroyed.
import os
import sys
from contextlib import contextmanager
from typing import Iterator, Optional

from imgui_bundle import imgui as _imgui     # first: _imgee checks against it, and shares its types

from . import _imgee as _m

globals().update({_k: getattr(_m, _k) for _k in dir(_m) if not _k.startswith("__")})

# The C++ sub-namespaces, importable as modules (from imgee import markdown).
for _name in ("timed_tooltip", "markdown"):
    _sub = _m
    for _part in _name.split("."):
        _sub = getattr(_sub, _part)
    sys.modules[f"{__name__}.{_name}"] = _sub
sys.modules[f"{__name__}.md"] = _m.markdown

# ImGee's Roboto set, for imgee.set_font_role() and io.fonts.add_font_from_file_ttf()
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_m._set_font_dir(FONT_DIR)

from . import themes  # noqa: E402  (a Python additions: THEME_NAMES, apply_theme, SharedTheme)



# Context managers for ImGee's begin / end pairs (a Python addition). Each yields what the begin call
# returned and always makes the matching end call, even after a `return` or an exception in the body.
# The begin_* / end_* functions remain available.
@contextmanager
def anchored_popup(str_id: str, flags: int = 0, opaque_popup: bool = True,
                   clamp_to_viewport: bool = True) -> Iterator[bool]:
    """begin_anchored_popup() ... imgui.end_popup(): yields True while the popup is open."""
    if not begin_anchored_popup(str_id, flags, opaque_popup, clamp_to_viewport):   # noqa: F821  (bound from _imgee)
        yield False                                     # closed: the body still runs (a `with` always does)
        return
    try:
        yield True
    finally:
        _imgui.end_popup()


@contextmanager
def menu_bar(str_id: str, config: Optional["MenuBarConfig"] = None,         # noqa: F821
             state: Optional["MenuBarState"] = None) -> Iterator[bool]:    # noqa: F821
    """begin_menu_bar() ... end_menu_bar(): the body always runs (yields True)."""
    began = begin_menu_bar(str_id, config, state)       # noqa: F821
    try:
        yield began
    finally:
        if began:
            end_menu_bar()                              # noqa: F821


@contextmanager
def menu(label: str, tooltip_md: Optional[str] = None, enabled: bool = True, width: float = 0.0,
         anchor: Optional["PopupAnchor"] = None, align: Optional["PopupAlign"] = None) -> Iterator[bool]:  # noqa: F821
    """begin_menu() ... end_menu(): yields True while this menu of the menu bar is open."""
    if not begin_menu(label, tooltip_md, enabled, width, anchor, align):   # noqa: F821  (None: the menu bar's)
        yield False
        return
    try:
        yield True
    finally:
        end_menu()                                      # noqa: F821


def _stationary(name, begin, end):
    """A context manager: begin() ... end(str_id), as the context managers above; yields True while the tooltip is
    shown (draw its content then); end is called only after a begin that returned True."""
    @contextmanager
    def cm(str_id, *args, **kwargs) -> Iterator[bool]:
        if not begin(str_id, *args, **kwargs):
            yield False
            return
        try:
            yield True
        finally:
            end(str_id)
    cm.__name__ = cm.__qualname__ = name
    cm.__module__ = timed_tooltip.__name__                                                  # noqa: F821
    cm.__doc__ = f"with {name}(...) as shown: {begin.__name__}() ... end_stationary_tooltip(); same arguments."
    setattr(timed_tooltip, name, cm)                                                        # noqa: F821


_stationary("stationary_tooltip", timed_tooltip.begin_stationary_tooltip,                   # noqa: F821
            timed_tooltip.end_stationary_tooltip)                                           # noqa: F821
_stationary("stationary_tooltip_proxy", timed_tooltip.begin_stationary_tooltip_proxy,       # noqa: F821
            timed_tooltip.end_stationary_tooltip)                                           # noqa: F821

del os, sys, _m, _name, _sub, _part, contextmanager, Iterator, Optional, _stationary
