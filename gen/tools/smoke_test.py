"""Headless smoke test: run ImGui frames, call ~50 imgee functions.

    python -I -u gen/tools/smoke_test.py    (a Python 3.12 with this imgee installed: pip install dist/imgee-*.whl)

One ERR is expected: the deliberate bad-color call (checks the overload error message)."""
import sys

from imgui_bundle import imgui
import imgee

tt, md = imgee.timed_tooltip, imgee.markdown
print("ImGee", imgee.IMGEE_VERSION, "functions:", len([n for n in dir(imgee) if not n.startswith("_")]))

ctx = imgui.create_context()
io = imgui.get_io()
io.display_size = (800, 600)
io.backend_flags |= imgui.BackendFlags_.renderer_has_textures

failures = []


def check(label, fn):
    try:
        r = fn()
        print(f"  ok  {label}: {r!r}"[:160])
        return r
    except Exception as e:  # noqa: BLE001
        failures.append(f"{label}: {type(e).__name__}: {e}")
        print(f"  ERR {label}: {type(e).__name__}: {e}"[:200])


def frame(body):
    imgui.new_frame()
    imgui.begin("test")
    body()
    imgui.end()
    imgui.render()


v = {"f": 0.5, "i": 3, "b": False, "combo": 1, "knob": 0.25}


def body():
    check("slider", lambda: imgee.slider("Plain", v["f"], 0.0, 1.0))
    check("slider v_default", lambda: imgee.slider("Gain", v["f"], 0.0, 1.0, 0.5))
    check("slider v_default kw + tooltip", lambda: imgee.slider("Gain2", v["f"], 0.0, 1.0, v_default=0.5, reset_tooltip="r"))
    check("slider None + tooltip (ignored)", lambda: imgee.slider("Gain3", v["f"], 0.0, 1.0, reset_tooltip="r"))
    check("slider_int", lambda: imgee.slider_int("Count", v["i"], 0, 10))
    check("slider_int v_default", lambda: imgee.slider_int("Count2", v["i"], 0, 10, 5))
    check("slider_percent", lambda: imgee.slider_percent("Pct", 0.4))
    check("slider_percent v_default", lambda: imgee.slider_percent("Pct2", 0.4, v_default=1.0))
    check("drag", lambda: imgee.drag("Drag", v["f"]))
    check("drag v_default", lambda: imgee.drag("Drag2", v["f"], 0.01, 0.0, 1.0, 0.5))
    check("drag_int v_default", lambda: imgee.drag_int("DragI", v["i"], v_default=0))
    check("combo", lambda: imgee.combo("Combo", v["combo"], ["a", "b", "c"]))
    check("combo default_item", lambda: imgee.combo("Combo2", v["combo"], ["a", "b", "c"], 0))
    check("checkbox int (truthy)", lambda: imgee.checkbox("MWC", 1))
    check("toggle_item_on_mouse_wheel int", lambda: (imgui.button("TI"), imgee.toggle_item_on_mouse_wheel(0))[1])
    check("menu_item int", lambda: imgee.menu_item("ML", "", 0))
    check("knob v_default", lambda: imgee.knob("KnobR", v["knob"], v_default=0.5))
    check("knob", lambda: imgee.knob("Knob", v["knob"]))
    check("knob_ex", lambda: imgee.knob_ex("KnobEx", v["knob"], 0.0, 1.0))
    check("knob_ex OFF detent", lambda: imgee.knob_ex("KnobExOff", 0.5, 0.05, 1.0, v_off=0.0))
    check("knob_dimmer no detent", lambda: imgee.knob_dimmer("Dim", 0.5, v_off=None))

    def _v_off_not_below_v_min():
        try:
            imgee.knob_ex("KnobBad", 0.5, 0.0, 1.0, v_off=0.0)
        except ValueError as e:
            return str(e)
        raise AssertionError("v_off >= v_min did not raise ValueError")
    check("knob_ex v_off >= v_min raises", _v_off_not_below_v_min)
    check("toggle_button", lambda: imgee.toggle_button("T", v["b"]))
    check("toggle_button int (truthy)", lambda: imgee.toggle_button("Ti", 1, item_tooltips=["off", "on"]))
    check("toggle_button size=None", lambda: imgee.toggle_button("Tn", 0, size=None))
    check("toggle_button size tuple", lambda: imgee.toggle_button("Ts", True, (60, 0)))
    check("toggle_buttons", lambda: imgee.toggle_buttons("TB", True, "Off", "On"))
    check("toggle_buttons int + size", lambda: imgee.toggle_buttons("TBi", 1, "Off", "On", size=(80, 0)))
    check("toggle_buttons_ex", lambda: imgee.toggle_buttons_ex("TBx", 0, "Off", "On"))
    check("copy_button size=None", lambda: imgee.copy_button("cpy", "text", size=None))
    check("badge icon_size=None", lambda: imgee.badge("B", icon_size=None))
    check("badge variant", lambda: imgee.badge("OK", imgee.BadgeVariant.success))
    check("badge color tuple", lambda: imgee.badge("RGB", (1.0, 0.0, 0.0)))
    check("badge color int", lambda: imgee.badge("U32", 0xFF00FF00))
    check("badge colors pair", lambda: imgee.badge("V4", (imgui.ImVec4(0, 0, 1, 1), (1, 1, 1, 1))))
    check("badge vector icon", lambda: imgee.badge("I", icon="check"))
    check("badge icon only", lambda: imgee.badge(icon="star"))
    check("pill", lambda: imgee.pill("pill"))
    check("kbd", lambda: imgee.kbd("Ctrl"))
    check("kbd variant", lambda: imgee.kbd("Alt", imgee.BadgeVariant.info))
    check("kbd color", lambda: imgee.kbd("Shift", (0.2, 0.2, 0.2, 1)))
    check("markdown.text wrap=False", lambda: md.text("**bold** and *italic*", wrap=False))
    check("markdown.text", lambda: md.text("# Heading\nbody"))
    check("markdown.text config", lambda: md.text("wrapped text", True, imgee.MarkdownConfig()))
    check("md alias", lambda: imgee.md.text("x"))
    check("markdown.button", lambda: md.button("**Go**"))
    check("markdown.button tooltip", lambda: md.button("Go2", "tip *md*"))
    check("tooltip text", lambda: tt.text("hello"))
    check("tooltip text_md_proxy", lambda: tt.text_md_proxy("prox", False, "**tip**"))
    check("text_md", lambda: tt.text_md("**x**"))
    check("text wrap=False", lambda: tt.text("line one\nline two", wrap=False))
    check("text_md wrap=False", lambda: tt.text_md("**x**", False, config=tt.get_current_tooltip_config()))
    check("text_proxy all options", lambda: tt.text_proxy("##p", True, "tip", False, True, False, tt.get_current_tooltip_config()))
    check("text_md_proxy int id", lambda: tt.text_md_proxy(12345, False, "**tip**", toggle_on_click=False, is_clicked=True))
    check("text toggle_on_click", lambda: tt.text("tip", toggle_on_click=True))
    check("text_md toggle_on_click wrap=False", lambda: tt.text_md("**tip**", False, True, tt.get_current_tooltip_config()))
    check("begin_stationary_tooltip", lambda: tt.begin_stationary_tooltip("tip-id"))
    check("begin_stationary_tooltip click options", lambda: tt.begin_stationary_tooltip("tip-id2", toggle_on_click=True,
                                                                                       is_clicked=False, config=None))
    def _cm():
        with tt.stationary_tooltip("tip-cm") as shown:
            if shown:
                imgui.text("x")
        with tt.stationary_tooltip_proxy(5, False) as shown:
            pass
    check("stationary_tooltip context managers", _cm)
    check("mark_item_interacted config", lambda: tt.mark_item_interacted(config=tt.get_current_tooltip_config()))
    check("spinner", lambda: imgee.spinner("spin"))
    check("radial_timer", lambda: imgee.radial_timer("rt", 0.5, color=(1, 0, 0)))
    check("icon", lambda: imgee.icon("gear"))
    check("is_vector_icon", lambda: imgee.is_vector_icon("Gear"))
    check("select_pulldown", lambda: imgee.select_pulldown("Pick", 0, ["one", "two"]))
    check("menu_item defaults", lambda: imgee.menu_item("Item"))
    check("toggle_on_click=False after imgee.button", lambda: (imgee.button("TOC"), tt.text("tip", toggle_on_click=False))[1])
    check("radio_button", lambda: imgee.radio_button("R", True))
    check("radio_button int", lambda: imgee.radio_button("R2", 1, 2))
    check("selectable int", lambda: imgee.selectable("SL", 1))
    check("button -> LinkClickResult", lambda: (repr(imgee.button("B", (40, 0))), bool(imgee.button("B2"))))
    check("small_button -> LinkClickResult", lambda: imgee.small_button("SB").clicked)
    check("menu_item -> LinkClickResult", lambda: type(imgee.menu_item("MI")[0]).__name__)
    check("markdown.text_link -> LinkClickResult", lambda: type(md.text_link("[x](y)")).__name__)
    check("cycle_item_on_mouse_wheel", lambda: imgee.cycle_item_on_mouse_wheel(0, 0, 5))
    check("cycle count form", lambda: imgee.cycle_item_on_mouse_wheel(0, 5, True))
    check("copy_button", lambda: imgee.copy_button("cb", "text"))
    check("styled_text", lambda: imgee.styled_text("<style red>red</style>"))
    st = imgee.DocumentViewerState()
    cfg = imgee.DocumentViewerConfig()
    cfg.title = "My doc"
    check("cfg.title", lambda: cfg.title)
    check("document_viewer", lambda: imgee.document_viewer("doc", text="# Title\ntext", state=st, config=cfg, size=(300, 200)))
    zs = imgee.ZoomableViewportState()
    if check("begin_zoomed_viewport", lambda: imgee.begin_zoomed_viewport("zv", zs, (100, 100))) is not None:
        check("end_zoomed_viewport", lambda: imgee.end_zoomed_viewport(zs))
    check("open_file_dialog -> (is_open, filepath)", lambda: imgee.open_file_dialog("Open", True, ""))
    check("open_file_dialog closed -> (False, None)", lambda: imgee.open_file_dialog("Open2", False, ""))


for i in range(3):
    frame(body)
    if i == 0:
        n = len(failures)

check("style_colors_rusty", lambda: imgee.style_colors_rusty())
check("set_default_reset_button_label", lambda: imgee.set_default_reset_button_label("R", "U"))
check("get_default_reset_button_label", lambda: imgee.get_default_reset_button_label())
c = tt.TooltipConfig()
check("set_default_tooltip_config", lambda: tt.set_default_tooltip_config(c))
check("get_default_tooltip_config", lambda: tt.get_default_tooltip_config())
check("Config alias", lambda: tt.Config is tt.TooltipConfig)
check("markdown.register_tag", lambda: imgee.markdown.register_tag("x", lambda a, b: None))
check("bad color", lambda: imgee.badge("bad", "red"))
check("live_contexts", lambda: imgee.live_contexts())
imgui.destroy_context(ctx)
check("live_contexts after destroy", lambda: imgee.live_contexts())
print("FAILURES:", len(failures))
for f in failures:
    print("  ", f)
