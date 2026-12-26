"""Does imgee, with its private copy of ImGui's core, really work inside the installed imgui_bundle? No window needed."""
import ctypes
import http.server
import os
import struct
import threading
import time
import zlib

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
    imgui.set_next_window_size(imgui.ImVec2(700, 500), imgui.Cond_.always)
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


def test_badge_and_pill_forms(ctx):
    """badge / pill: one function each over ImGee's Badge / BadgeNamed (Pill / PillNamed) forms (hand.cpp)."""
    def width(draw):
        def measured():
            draw()
            return imgui.get_item_rect_size().x
        return frame(measured)[0]

    def error(draw):                                     # (caught inside the frame: ImGui's begin/end stay paired)
        def caught():
            try:
                draw()
            except Exception as e:                       # pylint: disable=broad-exception-caught
                return e
            return None
        return frame(caught)[0]

    plain = width(lambda: imgee.badge("Hello"))
    for colors in (imgee.BadgeVariant.success, (1.0, 0.0, 0.0), 0xFF00FF00, imgui.ImVec4(0, 0, 1, 1),
                   ((1.0, 0.0, 0.0), (1, 1, 1)), [imgui.ImVec4(0, 0, 1, 1), 0xFFFFFFFF]):
        assert width(lambda: imgee.badge("Hello", colors)) == plain
        assert width(lambda: imgee.pill("Hello", colors=colors)) > 0
    assert width(lambda: imgee.badge("Hello", rounding=0.0)) == plain

    with_icon = width(lambda: imgee.badge("Hello", icon="star"))
    assert with_icon > plain
    assert width(lambda: imgee.badge("Hello", icon="fa-star")) == with_icon      # any accepted spelling
    assert 0 < width(lambda: imgee.badge(icon="star")) < with_icon                # icon only
    assert width(lambda: imgee.badge("Hello", icon=1)) > plain                   # a texture id

    # a registered image wins over a vector icon of the same name (headless, its texture is never uploaded: no icon)
    imgee.register_memory_image("star", png(4, 4))
    try:
        assert width(lambda: imgee.badge("Hello", icon="star")) == plain
    finally:
        imgee.unregister_memory_image("star")

    assert isinstance(error(lambda: imgee.badge("Hello", icon="nosuch")), ValueError)
    assert "unknown icon 'nosuch'" in str(error(lambda: imgee.pill("Hello", icon="nosuch")))
    for bad in (lambda: imgee.badge("Hello", icon=1.5), lambda: imgee.badge("Hello", "red"),
                lambda: imgee.badge("Hello", ((1, 0, 0), "white")), lambda: imgee.badge("Hello", None)):
        assert isinstance(error(bad), TypeError)
    assert not any(hasattr(imgee, n) for n in ("badge_named", "pill_named", "tag", "key", "key_cap"))

    # kbd: colors=None and None inside the pair are the theme's
    cap = width(lambda: imgee.kbd("Ctrl+S"))
    assert cap > 0
    for colors in (None, imgee.BadgeVariant.default, imgee.BadgeVariant.danger, (0.2, 0.2, 0.2, 1), 0xFF202020,
                   ((0.2, 0.2, 0.2), (1, 1, 1)), (None, (1, 0.6, 0)), ((0.2, 0.2, 0.2), None)):
        assert width(lambda: imgee.kbd("Ctrl+S", colors)) == cap
        assert width(lambda: imgee.kbd("Ctrl+S", colors=colors)) == cap
    for bad in (lambda: imgee.kbd("K", "red"), lambda: imgee.kbd("K", ((1, 0, 0), "x"))):
        assert isinstance(error(bad), TypeError)


def test_icon_button_label(ctx):
    """icon_button(label, ...): no visible text ("##id") is ImGee's IconButton, else ButtonIcon (hand.cpp)."""
    def size(draw):
        def measured():
            draw()
            return tuple(imgui.get_item_rect_size())
        return frame(measured)[0]

    square = size(lambda: imgee.icon_button("##g", "gear"))
    assert square[0] == pytest.approx(square[1]) and square[0] > 0                  # icon only: square
    with_text = size(lambda: imgee.icon_button("Settings##s", "gear"))
    assert with_text[0] > square[0] and with_text[1] == pytest.approx(square[1])     # icon + text, ## hidden
    assert size(lambda: imgee.icon_button("Settings##s", "gear", icon_on_right=True)) == with_text
    assert size(lambda: imgee.icon_button("##g", "gear", (40, 40))) == (40, 40)
    assert frame(lambda: imgee.icon_button("##g", "gear", tooltip="tip", icon_color=(1, 0, 0)))[0] is False
    assert not hasattr(imgee, "button_icon")
    frame(lambda: (imgee.copy_button(label="Copy link##l", text_to_copy="x"),
                   imgee.copy_last_item_button(label="##c", fallback_text="y")))


def test_icon_and_image_names(ctx):
    """vector_icon_names(): read from ImGui::IsVectorIcon at generate time; memory_image_names(): the registry."""
    names = imgee.vector_icon_names()
    assert len(names) >= 28 and len(set(names)) == len(names)
    assert {"undo", "gear", "warning", "plane"} <= set(names)
    assert all(imgee.is_vector_icon(n) for n in names)
    assert not any(n in names for n in ("cog", "fa-gear", "folder"))             # aliases and non-icons are not listed
    before = set(imgee.memory_image_names())
    imgee.register_memory_image("zz_icon", png(2, 2))
    imgee.register_memory_image("aa_icon", png(2, 2))
    try:
        listed = imgee.memory_image_names()
        assert {"aa_icon", "zz_icon"} <= set(listed) and listed == sorted(listed)
    finally:
        imgee.unregister_memory_image("zz_icon")
        imgee.unregister_memory_image("aa_icon")
    assert set(imgee.memory_image_names()) == before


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


def png(width, height):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress((b"\0" + b"\xff\0\0" * width) * height)) + chunk(b"IEND", b""))


@pytest.fixture
def web():
    """A web server on this machine with one image, any /*.png: (its address, the paths requested)."""
    requested = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            requested.append(self.path)
            body = png(37, 19)
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", requested
    server.shutdown()
    server.server_close()


_next_texture = iter(range(1, 10000))


def upload_textures():
    """What a renderer does after each frame: {texture id: (width, height)} of the current context."""
    out = {}
    for tex in imgui.get_platform_io().textures:
        if tex.status == imgui.ImTextureStatus.want_create:
            tex.set_tex_id(next(_next_texture))
        if tex.status in (imgui.ImTextureStatus.want_create, imgui.ImTextureStatus.want_updates):
            tex.status = imgui.ImTextureStatus.ok
        out[tex.tex_id] = (tex.width, tex.height)
    return out


def draws_image(draw, size, timeout=10.0):
    """Run frames until one draws with a texture of this size."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        frame(draw)
        textures = upload_textures()
        for draw_list in imgui.get_draw_data().cmd_lists:
            for cmd in draw_list.cmd_buffer:
                if cmd.elem_count and textures.get(cmd.tex_ref.get_tex_id()) == size:
                    return True
        time.sleep(0.02)
    return False


def viewer(markdown, base_dir=None):
    state, config = imgee.DocumentViewerState(), imgee.DocumentViewerConfig()
    if base_dir is not None:
        config.base_dir = str(base_dir)
    return lambda: imgee.document_viewer("doc", markdown, state, config)


def test_document_viewer_web_image_in_two_windows(web):
    address, requested = web
    draw = viewer(f"![red]({address}/web.png)")
    a, b = new_context(), new_context()
    for c in (a, b):                      # each window has textures of its own; one download serves both
        imgui.set_current_context(c)
        assert draws_image(draw, (37, 19)), requested
    assert requested == ["/web.png"]
    imgui.set_current_context(a)
    imgui.destroy_context(a)
    imgui.set_current_context(b)
    assert draws_image(draw, (37, 19))
    imgui.destroy_context(b)


def test_document_viewer_file_image(ctx, tmp_path):
    (tmp_path / "local.png").write_bytes(png(23, 11))
    assert draws_image(viewer("![red](local.png)", tmp_path), (23, 11))


def test_markdown_does_not_download(ctx, web):
    address, requested = web
    assert not draws_image(lambda: imgee.markdown.text(f"![red]({address}/text.png)"), (37, 19), timeout=1.0)
    assert requested == []


def font_role_names():
    """The current context's fonts for Markdown's styles (what get_font() falls back to, where a role is unset)."""
    R = imgee.ImFontRole
    return {r: imgee.get_font(getattr(R, r)).get_debug_name() for r in ("bold", "italic", "bold_italic", "monospace")}


ROBOTO = {"bold": "Roboto-Bold.ttf", "italic": "Roboto-Italic.ttf", "bold_italic": "Roboto-BoldItalic.ttf",
          "monospace": "RobotoMono-Regular.ttf"}


def test_fonts_automatic(ctx):
    """A plain imgui_bundle window: the first imgee call in a frame loads ImGee's fonts (else *italic* is grey)."""
    assert frame(lambda: (imgee.markdown.text("*italic*"), font_role_names())[1])[0] == ROBOTO


def test_fonts_set_by_the_host_are_kept(ctx):
    """A host that sets its own roles before the first frame (as xp_imgui's windows do) is left alone."""
    mine = imgui.get_io().fonts.add_font_from_file_ttf(os.path.join(imgee.FONT_DIR, "Roboto-Medium.ttf"), 16)
    imgee.set_font_role(imgee.ImFontRole.bold, mine)
    names = frame(lambda: (imgee.markdown.text("**bold**"), font_role_names())[1])[0]
    assert names["bold"] == "Roboto-Medium.ttf" and names["italic"] != "Roboto-Italic.ttf"


def test_fonts_set_in_the_first_frame_are_kept(ctx):
    """As the docs show: fonts assigned in the draw function's first frame -- imgee then loads none of its own."""
    def draw():
        atlas = imgui.get_io().fonts
        imgee.set_font_role(imgee.ImFontRole.bold,
                            atlas.add_font_from_file_ttf(os.path.join(imgee.FONT_DIR, "Roboto-Medium.ttf"), 16))
        imgee.markdown.text("**bold** and *italic*")
        return [f.get_debug_name() for f in atlas.fonts]
    assert frame(draw)[0][-1] == "Roboto-Medium.ttf" and "Roboto-Italic.ttf" not in frame(draw)[0]


def test_load_fonts(ctx):
    assert imgee.load_fonts(20) is True
    assert font_role_names() == ROBOTO
    assert imgee.get_font(imgee.ImFontRole.italic).legacy_size == 20
    R = imgee.ImFontRole
    got = {r: (imgee.get_font(getattr(R, r)).get_debug_name(), imgee.get_font(getattr(R, r)).legacy_size)
           for r in ("small", "title", "bold_large", "monospace_medium")}
    assert got == {"small": ("Roboto-Regular.ttf", 17), "title": ("Roboto-Bold.ttf", 25),
                   "bold_large": ("Roboto-Bold.ttf", 30), "monospace_medium": ("RobotoMono-Regular.ttf", 20)}


def heading_heights():
    """Heights of the same word as #, ##, ### and bold text (not widths: the rule under a heading is full width)."""
    return frame(lambda: [imgee.markdown.calc_text_size(m, 600.0)[1]
                          for m in ("# Heading", "## Heading", "### Heading", "**Heading**")])[0]


def test_headings_get_smaller_by_level(ctx):
    """With ImGee's fonts (each heading's font loaded at its own size)."""
    h1, h2, h3, bold = heading_heights()
    assert h1 > h2 > h3 > bold


def test_headings_with_only_a_bold_role(ctx):
    """No heading, title or bold_large role: the bold font, scaled. ImGee scales by the body font's nominal size, so
    the body is a font loaded at the size it is drawn (ImGui's built-in one says 13 at any size: a smaller ###)."""
    add = imgui.get_io().fonts.add_font_from_file_ttf
    add(os.path.join(imgee.FONT_DIR, "Roboto-Regular.ttf"), 16)
    imgui.get_style().font_size_base = 16
    imgee.set_font_role(imgee.ImFontRole.bold, add(os.path.join(imgee.FONT_DIR, "Roboto-Bold.ttf"), 16))
    h1, h2, h3, bold = heading_heights()
    assert h1 > h2 > h3 > bold


def test_heading_role_is_used_at_its_own_size(ctx):
    add = imgui.get_io().fonts.add_font_from_file_ttf
    path = os.path.join(imgee.FONT_DIR, "Roboto-Bold.ttf")
    imgee.set_font_role(imgee.ImFontRole.bold, add(path, 16))
    imgee.set_font_role(imgee.ImFontRole.heading1, add(path, 40))
    h1, h2, h3, bold = heading_heights()
    assert h1 - h2 == pytest.approx(40 - 16 * 1.25, abs=1.5) and h2 > h3 > bold


def test_no_window_needed():
    """Process-wide settings and state objects work before any ImGui context exists (e.g. in a plugin's start)."""
    imgui.set_current_context(None)
    config = imgee.timed_tooltip.get_current_tooltip_config()
    config.hover_delay_cycles = 7
    imgee.timed_tooltip.set_default_tooltip_config(config)
    assert imgee.timed_tooltip.get_current_tooltip_config().hover_delay_cycles == 7
    imgee.timed_tooltip.set_default_tooltip_config(None)
    state = imgee.ZoomableViewportState()
    assert imgee.set_viewport_zoom(state, 1.5) and imgee.step_viewport_zoom(state, 0.25)
    assert imgee.reset_viewport_zoom(state)


def test_new_defaults_need_no_window():
    """1.7.2's process-wide defaults (checkbox scale, popup anchor gap) work without an ImGui context."""
    imgui.set_current_context(None)
    scale, gap = imgee.get_default_checkbox_scale(), imgee.get_default_popup_anchor_gap()
    imgee.set_default_checkbox_scale(1.25)
    imgee.set_default_popup_anchor_gap(3.0)
    assert imgee.get_default_checkbox_scale() == 1.25 and imgee.get_default_popup_anchor_gap() == 3.0
    imgee.set_default_checkbox_scale(scale)
    imgee.set_default_popup_anchor_gap(gap)


def test_anchor_gap_none():
    """ImGee's FLT_MAX anchor gap (unset) is None everywhere: the global default and MenuBarConfig.anchor_gap_y."""
    imgui.set_current_context(None)
    assert imgee.get_default_popup_anchor_gap() is None              # flush
    imgee.set_default_popup_anchor_gap(2.0)
    assert imgee.get_default_popup_anchor_gap() == 2.0
    imgee.set_default_popup_anchor_gap(None)
    assert imgee.get_default_popup_anchor_gap() is None
    config = imgee.MenuBarConfig()
    assert config.anchor_gap_y is None                               # the global default
    config.anchor_gap_y = 5.0
    assert config.anchor_gap_y == 5.0
    config.anchor_gap_y = None
    assert config.anchor_gap_y is None


def test_host_hoverless_pointer_callback(capsys):
    """The VR hoverless-pointer test is a Python callable; an exception is reported and counts as False."""
    tt = imgee.timed_tooltip
    imgui.set_current_context(None)
    assert tt.get_host_hoverless_pointer_callback() is None and not tt.is_host_hoverless_pointer()
    vr = [True]
    fn = lambda: vr[0]
    tt.set_host_hoverless_pointer_callback(fn)
    assert tt.get_host_hoverless_pointer_callback() is fn and tt.is_host_hoverless_pointer()
    vr[0] = False
    assert not tt.is_host_hoverless_pointer()
    tt.set_host_hoverless_pointer_callback(lambda: 1 / 0)
    assert not tt.is_host_hoverless_pointer()
    assert "ZeroDivisionError" in capsys.readouterr().err
    tt.set_host_hoverless_pointer_callback(None)
    assert tt.get_host_hoverless_pointer_callback() is None and not tt.is_host_hoverless_pointer()


def test_host_window_moving_and_wheel_interval_callbacks(capsys):
    """The other two host hooks ImgWindow wires (window moving; VR wheel ratchet) take Python callables too."""
    imgui.set_current_context(None)
    tt = imgee.timed_tooltip
    moving = lambda: True
    tt.set_host_window_moving_callback(moving)
    assert tt.get_host_window_moving_callback() is moving and tt.is_host_window_moving()
    tt.set_host_window_moving_callback(None)
    assert tt.get_host_window_moving_callback() is None and not tt.is_host_window_moving()
    interval = lambda: 0.4
    imgee.set_discrete_wheel_min_interval_callback(interval)
    assert imgee.get_discrete_wheel_min_interval_callback() is interval
    imgee.set_discrete_wheel_min_interval_callback(None)
    assert imgee.get_discrete_wheel_min_interval_callback() is None


def extent(draw, width=300):
    """(width, height) of what draw() draws in a child `width` wide."""
    def child():
        imgui.begin_child("c", (width, 400))
        dl, at, y = imgui.get_window_draw_list(), imgui.get_cursor_screen_pos(), imgui.get_cursor_pos_y()
        before = dl.vtx_buffer.size()
        draw()
        right = max(dl.vtx_buffer[i].pos.x for i in range(before, dl.vtx_buffer.size()))
        size = right - at.x, imgui.get_cursor_pos_y() - y
        imgui.end_child()
        return size
    frame(child)
    return frame(child)[0]


def test_markdown_wrap(ctx):
    """markdown.text / text_link: wrap=True wraps at config.wrap_width, else imgui.push_text_wrap_pos(), else the
    window's edge; wrap=False never, whatever the config says; the config passed is not changed."""
    long = "**Bold** and a line of plain words that is much longer than the window is wide, so it has to wrap"
    cfg = imgee.MarkdownConfig()
    cfg.wrap_width = 150.0

    def in_wrap_pos(f):
        imgui.push_text_wrap_pos(200.0)
        f(long)
        imgui.pop_text_wrap_pos()
    for f in (imgee.markdown.text, imgee.markdown.text_link):
        line = extent(lambda: f("one line"))[1]
        for off in (lambda: f(long, wrap=False), lambda: f(long, False, cfg)):
            assert extent(off)[1] == pytest.approx(line, abs=2)
        w, h = extent(lambda: f(long))
        assert 200 < w <= 300 and h > 1.5 * line
        w, h = extent(lambda: f(long, config=cfg))
        assert 100 < w <= 150 and h > 3 * line
        assert 150 < extent(lambda: in_wrap_pos(f))[0] <= 200
        for bad in (cfg, 150.0):                                 # (the config, or a width, where wrap belongs)
            with pytest.raises(TypeError):
                f(long, bad)
        with pytest.raises(TypeError):
            f(long, config=imgee.timed_tooltip.get_current_tooltip_config())
    assert cfg.wrap_width == 150.0
    assert isinstance(frame(lambda: imgee.markdown.text_link("x"))[0], imgee.LinkClickResult)
    assert frame(lambda: imgee.markdown.button("**Go**##b", "a *tip*", (80, 30)))[0] is False


@pytest.mark.parametrize("own_config", [False, True])
def test_markdown_link_tooltip(ctx, own_config):
    """Resting the mouse on a link shows its address: with a config of your own too."""
    config = imgee.MarkdownConfig() if own_config else None
    at = []

    def draw():
        at.append(imgui.get_cursor_screen_pos())
        imgee.markdown.text("[a link](https://www.x-plane.com)", config=config)
    frame(draw)
    lists = imgui.get_draw_data().cmd_lists_count
    imgui.get_io().add_mouse_pos_event(at[0].x + 5, at[0].y + 6)
    for _ in range(60):
        frame(draw)
    assert imgui.get_draw_data().cmd_lists_count > lists


def test_markdown_has_one_name_for_each(ctx):
    names = {n for n in dir(imgee.markdown) if not n.startswith("_")}
    assert names == {"text", "text_link", "calc_text_size", "button", "register_tag", "register_style_tag",
                     "register_tag_alias", "Config"}
    for gone in ("text_md", "text_wrapped_md", "text_markdown", "button_md", "calc_markdown_size", "delayed_tooltip_md",
                 "register_markdown_tag", "image_named", "MarkdownFormatType"):
        assert not hasattr(imgee, gone), gone


def test_tooltip_wrap_and_toggle(ctx):
    """wrap= and toggle_on_click= on text / text_md: wrap=False never wraps (ImGee's TextUnformatted), toggle_on_click
    is TextLink / TextMDLink; the config passed is not changed; config given by position where wrap belongs is
    refused."""
    tt = imgee.timed_tooltip
    cfg = tt.get_current_tooltip_config()
    width = cfg.default_wrap_width
    for f in (tt.text, tt.text_md):
        for wrap in (True, False):
            for toggle in (None, False, True):
                frame(lambda: (imgui.button("b"), f("a long line " * 20, wrap=wrap, toggle_on_click=toggle, config=cfg),
                               f("x", wrap, toggle)))
    assert cfg.default_wrap_width == width
    for f in (tt.text_proxy, tt.text_md_proxy):
        for wrap in (True, False):
            for toggle in (False, True):
                for clicked in (False, True):
                    frame(lambda: (imgui.button("b"), f("##p", True, "a long line " * 20, wrap, toggle, clicked, cfg),
                                   f(7, False, "x", is_clicked=clicked)))
        for kw in ({"toggle_on_click": None}, {"is_clicked": None}):  # proxies: no item to follow, so no None
            with pytest.raises(TypeError):
                f("##p", True, "x", **kw)
    assert cfg.default_wrap_width == width
    for gone in ("text_unformatted", "text_md_unformatted", "text_link", "text_md_link", "toggle_on_click",
                 "text_proxy_toggle"):
        assert not hasattr(tt, gone), gone
    with pytest.raises(TypeError):
        frame(lambda: (imgui.button("b"), tt.text("x", cfg)))



def test_stationary_tooltip_click_and_context_managers(ctx):
    """begin_stationary_tooltip[_proxy] take toggle_on_click / is_clicked / config, as text_proxy: a click with
    toggle_on_click=True opens the tooltip at once (no hover delay), the next click hides it. The context managers
    make the end call only after a begin that returned True; config_override is gone."""
    tt = imgee.timed_tooltip
    cfg = tt.get_current_tooltip_config()

    def draw(begin, *args, **kw):
        imgui.button("b")
        shown = begin(tip_id, *args, **kw)
        if shown:
            imgui.text("content")
            tt.end_stationary_tooltip(tip_id)
        return shown

    for tip_id, begin, args in (("##st", tt.begin_stationary_tooltip, ()),
                                ("##stp", tt.begin_stationary_tooltip_proxy, (True,))):
        assert not frame(lambda: draw(begin, *args, config=cfg))[0]                       # hover delay: not yet
        assert frame(lambda: draw(begin, *args, toggle_on_click=True, is_clicked=True, config=cfg))[0]   # at once
        assert frame(lambda: draw(begin, *args, is_clicked=False))[0]                       # stays open
        assert not frame(lambda: draw(begin, *args, toggle_on_click=True, is_clicked=True))[0]  # clicked: hidden
        choices = (False, True) if args else (None, False, True)          # proxy: no None
        for toggle in choices:
            for clicked in choices:
                frame(lambda: draw(begin, *args, toggle, clicked, cfg))
        with pytest.raises(TypeError):                   # (refused while parsing the arguments: no frame needed)
            begin("##st", *args, config_override=cfg)
        if args:
            with pytest.raises(TypeError):
                begin("##st", *args, toggle_on_click=None)

    def with_cm(cm, *args, **kw):
        imgui.button("b")
        with cm(tip_id, *args, **kw) as shown:
            if shown:
                imgui.text("content")
        return shown

    for tip_id, cm, args in (("##cm", tt.stationary_tooltip, ()), ("##cmp", tt.stationary_tooltip_proxy, (True,))):
        assert cm.__name__ in ("stationary_tooltip", "stationary_tooltip_proxy")
        assert not frame(lambda: with_cm(cm, *args))[0]
        assert frame(lambda: with_cm(cm, *args, toggle_on_click=True, is_clicked=True))[0]
        assert frame(lambda: with_cm(cm, *args, is_clicked=False))[0]       # end was called: no ImGui assert
        def raises():
            imgui.button("b")
            with pytest.raises(KeyError):
                with cm(tip_id, *args, is_clicked=False) as shown:
                    assert shown                                            # still open
                    raise KeyError
        frame(raises)                                    # the end call was made: the frame ends without an ImGui assert

def test_open_popup_at_item_gap(ctx):
    """anchor_gap_y=None passes ImGee's sentinel (the global default); a number is used as given."""
    def draw():
        imgui.button("menu")
        opened = imgee.open_popup_at_item("##m1") and imgee.open_popup_at_item("##m2", anchor_gap_y=4.0)
        if imgee.begin_anchored_popup("##m1"):
            imgui.end_popup()
        if imgee.begin_anchored_popup("##m2"):
            imgui.end_popup()
        return opened
    assert frame(draw)[0]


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
