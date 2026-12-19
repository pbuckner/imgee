"""Does imgee, with its private copy of ImGui's core, really work inside the installed imgui_bundle? No window needed."""
import ctypes
import os

import pytest
from imgui_bundle import imgui

import imgee


def new_context():
    ctx = imgui.create_context()
    imgui.set_current_context(ctx)
    io = imgui.get_io()
    io.set_ini_filename("")
    io.display_size = imgui.ImVec2(800, 600)
    io.delta_time = 1 / 60
    io.backend_flags |= imgui.BackendFlags_.renderer_has_textures.value
    return ctx


@pytest.fixture
def ctx():
    c = new_context()
    yield c
    imgui.set_current_context(c)
    imgui.destroy_context(c)


def frame(draw):
    """Run draw() in a window: (its result, vertices it added as imgui_bundle counts them)."""
    imgui.new_frame()
    imgui.begin("test")
    before = imgui.get_window_draw_list().vtx_buffer.size()
    result = draw()
    added = imgui.get_window_draw_list().vtx_buffer.size() - before
    imgui.end()
    imgui.render()
    return result, added


def test_one_nanobind_registry():
    api = ctypes.pythonapi
    api.PyInterpreterState_Get.restype = ctypes.c_void_p
    api.PyInterpreterState_GetDict.argtypes = [ctypes.c_void_p]
    api.PyInterpreterState_GetDict.restype = ctypes.py_object
    keys = [k for k in api.PyInterpreterState_GetDict(api.PyInterpreterState_Get()) if "nb_internals" in str(k)]
    print(keys)
    assert len(keys) == 1


def test_same_context_layout(ctx):
    for _ in range(7):
        frame(lambda: None)
    imgui.set_next_frame_want_capture_mouse(True)
    probe = imgee._imgee._layout_probe()
    assert probe["frame_count"] == 7 and probe["framerate_sec_per_frame_count"] == 7
    assert probe["want_capture_mouse_next_frame"] == 1
    seen = imgui.get_current_context()
    assert probe == {name: getattr(seen, name) for name in probe}


@pytest.mark.parametrize("draw, expected", [
    (lambda: imgee.toggle_button("toggle", True), (False, True)),
    (lambda: imgee.slider("slider", 0.5, 0.0, 1.0, v_default=0.25), (False, 0.5)),
    (lambda: imgee.knob("knob", 0.5), (False, 0.5)),
    (lambda: imgee.combo("combo", 1, ["a", "b"]), (False, 1)),
    (lambda: imgee.badge("badge"), None),
    (lambda: imgee.markdown.text("# Title\n**bold** and *italic*\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"), None),
], ids=["toggle", "slider", "knob", "combo", "badge", "markdown"])
def test_widget_draws(ctx, draw, expected):
    for _ in range(3):
        result, vertices = frame(draw)
    assert vertices > 0
    if expected is not None:
        assert result == expected


def test_click_reaches_widget(ctx):
    state, where = False, None

    def draw():
        nonlocal state, where
        changed, state = imgee.toggle_button("toggle", state)
        lo, hi = imgui.get_item_rect_min(), imgui.get_item_rect_max()
        where = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2)
        return changed

    frame(draw)
    frame(draw)
    io, changes = imgui.get_io(), 0
    io.add_mouse_pos_event(*where)
    frame(draw)
    for down in (True, False):
        io.add_mouse_button_event(0, down)
        for _ in range(2):
            changes += frame(draw)[0]
    assert state is True and changes == 1


def test_shared_types(ctx):
    """imgui_bundle's objects go into imgee, and imgee's come back as imgui_bundle's."""
    imgee.style_colors_charcoal(imgui.get_style())
    frame(lambda: imgee.badge("b", imgui.ImVec4(1, 0, 0, 1)))
    size = frame(lambda: imgee.markdown.calc_text_size("text"))[0]
    assert isinstance(size, imgui.ImVec2) and size.x > 0


def test_wraps_between_words(ctx):
    """ImGui's word-wrap table is a static that only building a font atlas fills in: our copy must do it itself."""
    text = "toolkit bundled with python bindings and sliders"

    def sizes():
        return [(width, tuple(imgee.markdown.calc_text_size(text, width)), tuple(imgui.calc_text_size(text, wrap_width=width)))
                for width in (70, 90, 110, 130, 170)]
    for width, ours, theirs in frame(sizes)[0]:
        assert ours[0] == pytest.approx(theirs[0], abs=1.5), f"wrapped at {width}: {ours}, imgui_bundle {theirs}"


def test_bundled_fonts_as_roles(ctx):
    roles = imgee.ImFontRole
    for role, name in ((roles.bold, "Roboto-Bold.ttf"), (roles.monospace, "RobotoMono-Regular.ttf")):
        font = imgui.get_io().fonts.add_font_from_file_ttf(os.path.join(imgee.FONT_DIR, name), 16)
        imgee.set_font_role(role, font)
        assert imgee.get_font(role) is font
    assert {"LICENSE-OFL-1.1.txt", "LICENSE-Apache-2.0.txt"} <= set(os.listdir(imgee.FONT_DIR))


def test_error_becomes_exception():
    imgui.set_current_context(None)
    with pytest.raises(RuntimeError, match="no current ImGui context"):
        imgee.toggle_button("x", True)


def test_two_windows():
    """One context per window, as xp_imgui has: destroying one leaves the other working, and no state behind."""
    base = imgee.live_contexts()
    a, b = new_context(), new_context()
    for _ in range(3):
        for c in (a, b):
            imgui.set_current_context(c)
            frame(lambda: (imgee.knob("k", 0.5), imgee.timed_tooltip.text("tip"), imgee.markdown.text("**x**")))
    assert imgee.live_contexts() == base + 2
    imgui.set_current_context(a)         # imgee last saw b: its cleanup of a must not touch b
    imgui.destroy_context(a)
    assert imgee.live_contexts() == base + 1
    imgui.set_current_context(b)
    assert frame(lambda: imgee.knob("k", 0.5))[1] > 0
    imgui.destroy_context(b)
    assert imgee.live_contexts() == base
