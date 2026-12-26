"""What gen_imgee.py binds, and how: the hand-made decisions. Everything else is mechanical.

Each entry is keyed by the C++ qualified name ("ImGui::Badge", "ImGui::TimedTooltip::Text").
After an ImGee update, gen_imgee.py reports functions that are new (not covered here) and
entries here whose C++ no longer exists.
"""

# Namespaces never bound: implementation detail, compatibility shims, host integration.
EXCLUDE_NAMESPACES = {
    "Detail": "implementation detail",
    "MarkdownDetail": "implementation detail",
    "TableDetail": "implementation detail",
    "WheelSliderDetail": "implementation detail",
    "ToggleButtonDetail": "implementation detail",
    "ZoomViewportDetail": "implementation detail",
    "DocViewerDetail": "implementation detail",
    "MarkdownExtDetail": "implementation detail",
    "ImGeeDemoDetail": "implementation detail",
    "ImGeeStbi": "image decoder (internal)",
    "ImGeeCompat": "ImGui version shims (internal)",
    "MarkdownImageService": "image loading/caching service, driven by cpp/hand.cpp",
    "ImGee": "host backend hooks, set by cpp/hand.cpp",
    # Text / TextUnformatted / TextLink forwarding to TimedTooltip::TextMD / TextMDUnformatted / TextMDLink:
    # timed_tooltip.text_md, text_md_unformatted, text_md_link cover them (user decision 2026-12-24)
    "ImGui::TimedTooltip::Markdown": "aliases of timed_tooltip.text_md / text_md_unformatted / text_md_link",
    "ImGui::Markdown::TimedTooltip": "aliases of timed_tooltip.text_md / text_md_unformatted / text_md_link",
}

# Whole headers not bound (still compiled into _imgui): their functions, enums and structs are skipped.
EXCLUDE_HEADERS = {
    "extensions/WindowChrome/imgui_window_chrome.h": "WindowChrome (new in 1.7.0): not bound yet (user decision 2026-12-16)",
    "extensions/Overlay/imgui_overlay_canvas.h": "OverlayCanvas (new in 1.7.0): not bound yet (user decision 2026-12-16)",
}

HOST = "host integration: the runtime (cpp/runtime.cpp) or the host window drives this"
INTERNAL = "renderer internal"
FNPTR = "takes a C function pointer (no Python callback support planned)"

EXCLUDE = {
    # -- host integration
    "ImGui::SetNamedTextureResolver": HOST,
    "ImGui::TimedTooltip::GetHostWindowMovingCallbackRef": "internal: storage of the window-moving callback",
    "ImGui::TimedTooltip::GetHostHoverlessPointerCallbackRef": "internal: storage of the hoverless-pointer callback",
    # -- tooltip aliases
    "ImGui::TimedTooltip::TimedTooltipMD": "C++ backward-compatibility alias of TextMD: timed_tooltip.text_md (user 2026-12-24)",
    "ImGui::TimedTooltip::GetConfig": "alias of GetCurrentTooltipConfig: get_current_tooltip_config (user 2026-12-24)",
    "ImGui::TimedTooltip::SetFontScalePolicy": "alias of SetDefaultFontScalePolicy: set_default_font_scale_policy (user 2026-12-24)",
    "ImGui::TimedTooltip::TextUnformatted": "text(text, wrap=False) (user decision 2026-12-24)",
    "ImGui::TimedTooltip::TextMDUnformatted": "text_md(text, wrap=False) (user decision 2026-12-24)",
    "ImGui::TimedTooltip::TextLink": "text(text, toggle_on_click=True) (user decision 2026-12-24)",
    "ImGui::TimedTooltip::ToggleOnClick": "text / text_md toggle_on_click=True / False (user decision 2026-12-24)",
    "ImGui::TimedTooltip::TextProxyToggle": "text_proxy(..., toggle_on_click=True) (user decision 2026-12-24)",
    "ImGui::TimedTooltip::TextMDLink": "text_md(text, toggle_on_click=True) (user decision 2026-12-24)",
    # -- tooltip internals
    "ImGui::TimedTooltip::GetTooltipStateMap": INTERNAL,
    "ImGui::TimedTooltip::HandleTooltipClick": INTERNAL,
    "ImGui::TimedTooltip::CalculateEffectiveTooltipFontScale": INTERNAL,
    "ImGui::TimedTooltip::GetActiveFontScale": INTERNAL,
    "ImGui::TimedTooltip::GetActiveTooltipID": INTERNAL,
    # -- markdown renderer internals (imgui_markdown.h)
    "ImGui::defaultMarkdownTooltipCallback": INTERNAL,
    "ImGui::defaultMarkdownFormatCallback": INTERNAL,
    "ImGui::Markdown::Render": "low-level entry point; text_md() / markdown.text() cover it",
    "ImGui::UnderLine": INTERNAL,
    "ImGui::RenderLine": INTERNAL,
    "ImGui::IsCharInsideWord": INTERNAL,
    "ImGui::AdjustWrapForTypography": INTERNAL,
    "ImGui::GetLastMarkdownRenderedLines": INTERNAL,
    "ImGui::DrawTextDecorationLine": INTERNAL,
    "ImGui::IsMarkdownEscapable": INTERNAL,
    "ImGui::TrimTrailingHeadingHashes": INTERNAL,
    "ImGui::ExpandTabs": INTERNAL,
    "ImGui::DefaultRenderCodeLine": INTERNAL,
    "ImGui::RenderCodeBlock": INTERNAL,
    "ImGui::RenderTableCell": INTERNAL,
    "ImGui::RenderTableBlock": INTERNAL,
    "ImGui::RenderInternal": INTERNAL,
    "ImGui::ApplyTableStateToMarkdown": INTERNAL,
    "ImGui::GetActiveMarkdownLightboxCloseRect": INTERNAL,
    "ImGui::GetActiveMarkdownLightboxImageRect": INTERNAL,
    "ImGui::GetActiveMarkdownLightboxCaptionPlateRect": INTERNAL,
    "ImGui::GetLastMarkdownImageRect": INTERNAL,
    "ImGui::GetLastMarkdownCaptionRect": INTERNAL,
    "ImGui::ParseMarkdownColor": INTERNAL,
    "ImGui::GetFontScale": INTERNAL,
    "ImGui::GetVisualScale": INTERNAL,
    "ImGui::GetDefaultMarkdownImageCallback": FNPTR,
    "ImGui::SetDefaultMarkdownImageCallback": FNPTR,
    "ImGui::GetDefaultMarkdownLinkCallback": FNPTR + "; links are routed by cpp/runtime.cpp",
    "ImGui::SetDefaultMarkdownLinkCallback": FNPTR + "; links are routed by cpp/runtime.cpp",
    "ImGui::Contrib::GetMouseWheelAutoDefeatEnabled": "duplicate of get_mouse_wheel_auto_defeat()",
    # -- internal-looking, removed after review (user decision 2026-12-16)
    "ImGui::Contrib::IsCurrentWindowScrollableY": "internal: same as imgui.get_scroll_max_y() > 0",
    "ImGui::GetEffectiveDiscreteWheelMinInterval": "internal: resolves the unbound host callback; = get_discrete_wheel_min_interval()",
    "ImGui::IsMarkdownClipboardSupported": "internal: whether markdown draws a Copy button",
    # -- C++ name-clash workarounds and duplicate aliases, removed (user decision 2026-12-17)
    **{q: "C++-only alias of the TextLink beside it (Contrib's name for it beside Dear ImGui's TextLink)"
       for q in ("ImGui::TextLinkContrib", "ImGui::Markdown::TextLinkContrib", "ImGui::TimedTooltip::TextLinkContrib",
                 "ImGui::TimedTooltip::Markdown::TextLinkContrib", "ImGui::Markdown::TimedTooltip::TextLinkContrib")},
    "ImGui::OpenDocument": "duplicate alias of open_url",
    "ImGui::TextLinkUnformatted": "same as text_link(text) (both TextUnformatted + hand cursor + tooltip toggle)",
    "ImGui::ExternalTextLink": "text_link(label, url, external=True)",
    "ImGui::NativeTextLink": "text_link(label)",
    **{q: "bound by hand as imgee." + n + " (hand.cpp): the Python name is imgui's (user 2026-12-17)"
       for q, n in (("ImGui::ButtonLink", "button"), ("ImGui::SmallButtonLink", "small_button"))},
    "ImGui::ShowLinkCursorOnHover": "= attach_item_cursor()",
    "ImGui::NativeMenuItem": "= imgui.menu_item",
    "ImGui::MenuItemContrib": "menu_item (MenuItemLink) does the same and more",
    **{q: "is_copied is only 'the Copied! label is showing' (true for `duration` after a click): use the plain one (user 2026-12-18)"
       for q in ("ImGui::CopyButtonEx", "ImGui::CopyLastItemButtonEx", "ImGui::CopyBufferButtonEx", "ImGui::CopyTextFieldButtonEx")},
    "ImGui::CopyBufferButton": "alias of copy_button (user 2026-12-18)",
    "ImGui::CopyTextFieldButton": "= copy_last_item_button(str_id) (user 2026-12-18)",
    "ImGui::CheckboxLink": "imgui.checkbox + hand cursor; checkbox (MouseWheelCheckbox) has the hand over its label",
    "ImGui::GetActiveMarkdownLightboxID": "internal telemetry: is_markdown_lightbox_open() covers it",
    "ImGui::SetDefaultRedoButtonLabel": "duplicate of set_default_restore_button_label() (user decision 2026-12-16)",
    "ImGui::GetDefaultRedoButtonLabel": "duplicate of get_default_restore_button_label() (user decision 2026-12-16)",
    "ImGui::NormalizeIconName": "internal: icon names are normalised wherever they are taken",
    "ImGui::GetVectorIconHorizontalBounds": "internal: badge layout",
    # -- markdown extension internals (imgui_markdown_ext.h)
    "ImGui::ParseMarkdownTagStyle": INTERNAL,
    "ImGui::PushMarkdownTagFont": INTERNAL,
    "ImGui::PopMarkdownTagFont": INTERNAL,
    "ImGui::EnsureTagFitsOnLine": INTERNAL,
    "ImGui::PreprocessMarkdownIconsAndShortcodes": INTERNAL,
    "ImGui::MeasureMarkdownLineWidth": INTERNAL,
    "ImGui::MeasureMarkdownLineWidthImpl": INTERNAL,
    "ImGui::PreprocessMarkdownBlockquotesAndAlerts": INTERNAL,
    "ImGui::PreprocessMarkdownCenteredBlocks": INTERNAL,
    "ImGui::ResolveMarkdownConfigFonts": INTERNAL,
    "ImGui::MarkdownExt": "low-level entry point; text_md() / markdown.text() cover it",
    "ImGui::RenderPreprocessedMarkdownExt": "internal: renders already-preprocessed text (MarkdownExt does both)",
    "ImGui::RenderInlineTaggedText": INTERNAL,
    "ImGui::GetCustomMarkdownTags": INTERNAL,
    "ImGui::ExpandInlineMarkdownEmphasisToTags": INTERNAL,
    # -- mouse wheel
    # -- the host owns the default Markdown config (fonts from the window's roles, link/image handling)
    "ImGui::GetDefaultMarkdownConfig": HOST,
    "ImGui::SetDefaultMarkdownConfig": HOST,
    "ImGui::GetActiveMarkdownConfig": HOST,
    # -- badge / pill take a registered image name as icon= (hand.cpp; user decision 2026-12-23)
    "ImGui::BadgeNamed": "merged into badge: icon=\"name\" (a registered image)",
    "ImGui::PillNamed": "merged into pill: icon=\"name\" (a registered image)",
    "ImGui::Tag": "an alias of Badge (named after Markdown's <tag>): not useful or needed (user decision 2026-12-23)",
    "ImGui::ButtonIcon": "merged into icon_button(label, ...): a label with visible text (user decision 2026-12-23)",
    "ImGui::Key": "an alias of Kbd (named after Markdown's <key>): not needed (user decision 2026-12-23)",
    "ImGui::KeyCap": "an alias of Kbd (named after Markdown's <keycap>): not needed (user decision 2026-12-23)",
}

# One name for each Markdown function, in imgee.markdown (user decision 2026-12-26).
EXCLUDE.update({
    **{f"ImGui::Markdown::{n}": "markdown.text(wrap=)" for n in ("TextWrapped", "TextUnformatted", "TextMD", "TextWrappedMD")},
    **{f"ImGui::{n}": "markdown.text()" for n in ("TextMD", "TextWrappedMD", "TextMarkdown", "TextWrappedMarkdown")},
    **{f"ImGui::Markdown::{n}": "markdown.text_link(wrap=)" for n in ("TextWrappedLink", "TextUnformattedLink")},
    **{f"ImGui::{n}": "markdown.text_link()" for n in ("TextMDLink", "TextMarkdownLink")},
    **{q: "markdown.calc_text_size()" for q in ("ImGui::CalcMarkdownSize", "ImGui::Markdown::CalcMarkdownSize",
                                                "ImGui::Markdown::CalcSize")},
    **{q: "markdown.button()" for q in ("ImGui::Markdown::ButtonMD", "ImGui::ButtonMD", "ImGui::ButtonMarkdown")},
    **{q: "timed_tooltip.text_md()" for q in ("ImGui::Markdown::DelayedTooltipMD", "ImGui::DelayedTooltipMD")},
    "ImGui::Markdown::SelectPulldown": "select_pulldown_md()",
    "ImGui::RegisterMarkdownTag": "markdown.register_tag()",
    "ImGui::RegisterMarkdownWidget": "markdown.register_tag()",
    "ImGui::RegisterMarkdownStyleTag": "markdown.register_style_tag()",
    "ImGui::RegisterMarkdownTagAlias": "markdown.register_tag_alias()",
    "ImGui::ImageNamed": "image()",
})

# Enums no bound function takes or returns (user decision 2026-12-26).
EXCLUDE_ENUMS = {"ImGui::MarkdownImageAlign", "ImGui::MarkdownImageFloat", "ImGui::MarkdownFormatType",
                 "ImGui::TableColumnAlign"}

_CB1 = "std::function<void (const std::string &)>"
_CB1_WHY = "C++ convenience wrapper around the (inner_text, param) callback form"

# Overloads dropped from a group that is otherwise bound (C++ signature substring -> reason).
EXCLUDE_OVERLOADS = {
    "ImGui::Markdown::CalcTextSize": [("ImGuiID hash_id, int pass", "internal two-pass layout form")],
    "ImGui::ShowImGeeDemoContent": [("ImGeeDemoHostHooks", "host hooks are C function pointers")],
    "ImGui::Markdown::RegisterTag": [(_CB1, _CB1_WHY)],
}

# ImVec2 parameters whose C++ default ImVec2(0, 0) means "the widget decides" (fit the text or font, fill
# the space, the image's own size...): Python takes None, the default, for that, and C++ gets ImGee's own
# default. A tuple still works, with 0 / negative per axis as in C++. Matched on the parameter's C++ name;
# only (0, 0) defaults qualify, so e.g. ImageNamed's uv0 is untouched.
AUTO_SIZE = r"(^|_)size(_arg)?$"

# Merged controls (user decision 2026-12-15): one Python function for a plain C++ control and its "with reset"
# twin. The reset form's v_default / default_item moves to just after `after`, default None: None calls `plain`
# (no reset button; reset_tooltip ignored), a value calls `reset`. No undo slot: ImGee remembers the restore
# value per window title + label until X-Plane quits. Both C++ functions and all their C++ aliases are otherwise
# not bound (EXCLUDE, MERGED below). Python name: (plain qualname, its overload regex, reset qualname, its
# overload regex, the parameter v_default follows).
MERGE = {
    "slider": ("ImGui::MouseWheelSlider", r"float \* v", "ImGui::SliderWithReset", r"float \* v", "v_max"),
    "slider_int": ("ImGui::MouseWheelSlider", r"int \* v", "ImGui::SliderWithReset", r"int \* v", "v_max"),
    "slider_percent": ("ImGui::PercentSlider", r"", "ImGui::PercentSliderWithReset", r"", "v_max"),
    "drag": ("ImGui::MouseWheelDrag", r"float \* v", "ImGui::DragWithReset", r"float \* v", "v_max"),
    "drag_int": ("ImGui::MouseWheelDrag", r"int \* v", "ImGui::DragWithReset", r"int \* v", "v_max"),
    "combo": ("ImGui::MouseWheelCombo", r"const char \*const\[\] items", "ImGui::ComboWithReset",
              r"const char \*const\[\] items", "items"),
    "knob": ("ImGui::Knob", r"", "ImGui::KnobWithReset", r"", "v_max"),
}
MERGED = "merged into one Python function with v_default=None (policy.MERGE)"
for _q in ("MouseWheelSlider", "SliderWithReset", "ResettableSlider", "MouseWheelSliderWithReset",
           "PercentSlider", "SliderPercent", "PercentSliderWithReset", "ResettablePercentSlider", "SliderPercentWithReset",
           "MouseWheelDrag", "DragWithReset", "ResettableDrag", "MouseWheelDragWithReset",
           "MouseWheelCombo", "ComboWithReset", "ResettableCombo", "MouseWheelComboWithReset",
           "Knob", "KnobWithReset", "RotaryDial"):
    EXCLUDE["ImGui::" + _q] = MERGED

# Python name overrides (C++ name -> snake_case). The default conversion splits CamelCase
# and keeps acronyms together (TextMDLink -> text_md_link, OpenURL -> open_url).
RENAME_WORDS = {"ImGee": "imgee"}

# Overload groups whose overloads mean different things: the Python shape proposed for each.
# gen_imgee.py lists any such group with no entry here as NEEDS A DECISION.
# Format: (python signature(s), note)
#
# The approach, in order of preference:
#   1. one function with keyword defaults, when the overloads are really one call with optional parts;
#   2. typed overloads under the one C++ name (nanobind dispatches them; the .pyi uses @overload),
#      when an argument's type says which is meant: str vs int, BadgeVariant vs color, float vs ImVec2.
#      nanobind tries every overload without conversion first, so bool / int / enum never mix;
#   3. a second name, only where the C++ difference is the value's type (float / int). A bool / int pair
#      is one name instead: the bool form (any bool value takes an int, by its truth).

_MENU = ("{name}(label: str, shortcut: str | None = None, p_selected: bool, enabled: bool = True) -> tuple[bool, bool]\n"
         "{name}_simple(label: str, shortcut: str | None = None, selected: bool = False, enabled: bool = True) -> bool")
_MENU_NOTE = ("The two C++ overloads take the same Python types (selected: bool vs bool*), so they cannot be "
              "overloads. Core imgui (imgui_bundle) has exactly this pair as menu_item / menu_item_simple; "
              "this follows it.")
_TOGGLE_ITEM = ("{name}(v: bool, wrap: bool = False, only_over_box: bool = True, consume: bool = True, "
                "hover_cursor: int = imgui.MouseCursor_.resize_ns) -> tuple[bool, bool]")
_TOGGLE_ITEM_NOTE = "The C++ overload that moves hover_cursor first is a convenience keywords already give: dropped."

SHAPES = {
    "ImGui::TimedTooltip::EndStationaryTooltip": (
        "end_stationary_tooltip(str_id: str | int | None = None) -> None",
        "None calls the no-argument C++ form, which ends the most recently begun tooltip."),
    "ImGui::EndZoomedViewport": (
        "end_zoomed_viewport(state: ZoomableViewportState | None = None) -> None",
        "None calls the no-argument C++ form."),
    "ImGui::Badge": (
        "badge(text: str | None = None, colors: BadgeVariant | Color | tuple[Color, Color] = BadgeVariant.default, "
        "icon: str | int | None = None, icon_size: ImVec2Like | None = None, rounding: float | None = None) -> None",
        "One function over every Badge and BadgeNamed form (user decision 2026-12-23), bound by hand: colors picks "
        "the variant or color form; a str icon is a registered image (BadgeNamed), else a vector icon (icon_name), "
        "else ValueError; an int icon is a texture id; text=None draws the icon only."),
    "ImGui::Pill": (
        "pill(text: str | None = None, colors: BadgeVariant | Color | tuple[Color, Color] = BadgeVariant.default, "
        "icon: str | int | None = None, icon_size: ImVec2Like | None = None) -> None",
        "As badge, over every Pill and PillNamed form."),
    "ImGui::Kbd": (
        "kbd(key_label: str, colors: BadgeVariant | Color | tuple[Color | None, Color | None] | None = None) -> None",
        "One function over every Kbd form (user decision 2026-12-23), bound by hand: colors=None (or the default "
        "variant) is the theme's key cap colors; a Color is the background; a (background, text) pair may hold None "
        "for either."),
    "ImGui::Markdown::Text": (
        "markdown.text(text: str, wrap: bool = True, config: MarkdownConfig | None = None) -> None",
        "One function over Text, TextWrapped and TextUnformatted, as the tooltips' text (user decision 2026-12-26), "
        "bound by hand. The wrap width and size forms: config.wrap_width."),
    "ImGui::Markdown::TextLink": (
        "markdown.text_link(text: str, wrap: bool = True, config: MarkdownConfig | None = None) -> LinkClickResult",
        "As markdown.text, over TextLink, TextWrappedLink and TextUnformattedLink."),
    "ImGui::Markdown::Button": (
        "markdown.button(label: str, tooltip_markdown: str = \"\", size: ImVec2Like | None = None, "
        "tooltip_wrap_width: float = 400.0, tooltip_allowed: bool = True) -> bool",
        "One form of the two C++ orders (user decision 2026-12-26), bound by hand."),
    "ImGui::TimedTooltip::TextMDProxy": (
        "timed_tooltip.text_md_proxy(str_id: str | int, is_hovered: bool, text: str, wrap: bool = True, "
        "toggle_on_click: bool | None = None, is_clicked: bool | None = None, config: TooltipConfig | None = None) -> bool",
        "Hand-bound, as text_proxy and text_md (user decision 2026-12-24): is_clicked=None is ImGui::IsItemClicked(), "
        "as ImGee's simple overloads."),
    "ImGui::CycleItemOnMouseWheel": (
        "@overload\ncycle_item_on_mouse_wheel(v: int, v_min: int, v_max: int, wrap: bool = False, "
        "natural_list_order: bool = True, consume: bool = True, hover_cursor: int = imgui.MouseCursor_.resize_ns)"
        " -> tuple[bool, int]\n"
        "@overload\ncycle_item_on_mouse_wheel(v: int, item_count: int, wrap: bool = False, "
        "natural_list_order: bool = True, consume: bool = True, hover_cursor: int = imgui.MouseCursor_.resize_ns)"
        " -> tuple[bool, int]",
        "The index forms are overloads (third argument int vs bool). The bool forms are not bound here: "
        "they are toggle_item_on_mouse_wheel(), which C++ also provides."),
    "ImGui::ToggleItemOnMouseWheel": (_TOGGLE_ITEM.format(name="toggle_item_on_mouse_wheel"), _TOGGLE_ITEM_NOTE),
    "ImGui::MouseWheelCheckbox": (
        "checkbox(label: str, v: bool | int, wrap: bool = False, only_over_box: bool = True, "
        "hover_cursor: int = imgui.MouseCursor_.resize_ns) -> tuple[bool, bool]", _TOGGLE_ITEM_NOTE),
    "ImGui::ToggleButton": (
        "toggle_button(label: str, v: bool | int, size: ImVec2Like | None = None, "
        "item_tooltips: Sequence[str] | None = None, allow_mouse_wheel: bool = True, "
        "hover_cursor: int = imgui.MouseCursor_.hand) -> tuple[bool, bool]",
        "11 C++ overloads -> 1 name. The (off_tooltip, on_tooltip) form is item_tooltips=(off, on); the "
        "forms that skip size or item_tooltips are keywords. v takes any truthy value (an int from "
        "xp.getDatai() works) and comes back as bool, so the int* / int& overloads are not bound."),
    "ImGui::ToggleButtons": (
        "toggle_buttons(label: str, v: bool | int, label_off: str, label_on: str, size: ImVec2Like | None = None, "
        "item_tooltips: Sequence[str] | None = None, allow_mouse_wheel: bool = True, "
        "hover_cursor: int = imgui.MouseCursor_.hand) -> tuple[bool, bool]\n"
        "toggle_buttons_ex(...same...) -> tuple[bool, bool, int]",
        "v as toggle_button; C++'s button_size is size, as everywhere else. toggle_buttons_ex is the same C++ "
        "call (there is no C++ ToggleButtonsEx) that also returns out_hovered_item: -1 none, 0 Off, 1 On -- "
        "as ImGee's CopyButton / CopyButtonEx. toggle_buttons passes nullptr for it."),
    "ImGui::RadioButtonLink": (
        "@overload\nradio_button(label: str, active: bool) -> bool\n"
        "@overload\nradio_button(label: str, v: int, v_button: int) -> tuple[bool, int]",
        "Typed overloads, as core imgui.radio_button; named as imgui's (imgee.X = imgui.X + hand cursor)."),
    "ImGui::SelectableLink": (
        "selectable(label: str, selected: bool, flags: int = 0, size: ImVec2Like | None = None) -> tuple[bool, bool]",
        "The pointer form only, as core imgui.selectable: the value form is selectable(...)[0] (user 2026-12-17)."),
    "ImGui::MenuItemLink": (
        "menu_item(label: str, shortcut: str | None = None, selected: bool = False, enabled: bool = True) -> tuple[LinkClickResult, bool]",
        "The pointer form only, given defaults: menu_item(label)[0] is the value form (user 2026-12-18)."),
    "ImGui::DocumentViewer": (
        "@overload\ndocument_viewer(str_id: str, text: str, state: DocumentViewerState, "
        "config: DocumentViewerConfig | None = None, size: ImVec2Like | None = None) -> bool\n"
        "@overload\ndocument_viewer(str_id: str, text: str, config: DocumentViewerConfig | None = None, "
        "size: ImVec2Like | None = None) -> bool",
        "Typed overloads (third argument state vs config), as C++. Caution: without a state, ImGee keeps one per "
        "id in a process-wide table that is never freed and is shared by every window using that id; "
        "the docs will recommend passing a DocumentViewerState."),
    "ImGui::CopyLastItemButton": (
        "copy_last_item_button(label: str, fallback_text: str | None = None, duration: float = 1.5, "
        "size: ImVec2Like | None = None, tooltip: str | None = None) -> bool",
        "One form: the fallback_text one, fallback_text=None for the other (user 2026-12-18). str_id is a label, "
        "as copy_button's (user 2026-12-23)."),
}


# ---- per-function parameter fixes for plain (non-SHAPES) functions ------------------------------------
# Applied to every form of the C++ function (both halves of an _int split). "rename": C++ names that read
# badly in Python; "required": parameters whose C++ default is dropped (must not follow a defaulted one);
# "order": Python parameter names (after renaming) put first, in that order; "name": the Python function name.
# "gate": {"param": p, "flag": f, "below": b[, "default": d]}: the C++ bool f is not a Python argument; it is on when
#     p (now T | None) is given, and p must then be below b (ValueError); None passes C++ p's own default.
PARAMS = {
    "ImGui::TimedTooltip::MarkItemInteracted": {"rename": {"config_override": "config"}},   # as every tooltip function
    # A chaser after any widget: the range is always the caller's, so no 0..1 / 0..100 default (2026-12-16).
    "ImGui::AdjustItemOnMouseWheel": {
        "rename": {"val_ref": "v", "min_val": "v_min", "max_val": "v_max", "scale": "step",
                   "set_custom_cursor": "set_cursor"},
        "required": ["min_val", "max_val"]},
    # C++ names leaking into Python (2026-12-16): knobs take v like slider / drag, as markdown takes config_override.
    # Knobs (2026-12-16): v like slider / drag; every knob orders (label, v, v_min, v_max, v_default[, v_off], ...).
    **{q: {"rename": {"p_value": "v"}} for q in ("ImGui::Knob", "ImGui::KnobWithReset")},
    "ImGui::KnobPercent": {"rename": {"p_value": "v"}, "order": ["label", "v", "v_min", "v_max", "v_default"]},
    # The OFF detent (2026-12-16): no has_off_detent argument -- v_off=None means none; v_off must be below v_min.
    "ImGui::KnobEx": {"rename": {"p_value": "v", "has_off_detente": "has_off_detent"},
                      "order": ["label", "v", "v_min", "v_max", "v_default", "v_off"],
                      "gate": {"param": "v_off", "flag": "has_off_detent", "below": "v_min", "default": "nullptr"}},
    "ImGui::DimmerKnob": {"name": "knob_dimmer", "rename": {"p_value": "v", "v_min_active": "v_min",
                                                           "has_off_detente": "has_off_detent"},
                          "gate": {"param": "v_off", "flag": "has_off_detent", "below": "v_min"},
                          "order": ["label", "v", "v_min", "v_max", "v_default", "v_off"]},
    "ImGui::ResetButton": {"rename": {"width_arg": "width"}},
    # ImGee calls it str_id, but shows the text before ## instead of "Copy": a label (user decision 2026-12-23)
    "ImGui::CopyButton": {"rename": {"str_id": "label"}},
    "ImGui::OpenURL": {"rename": {"url_or_path": "url"}},
    "ImGui::FilePickerCombo": {"join": {"extensions": ";"}},     # a str, or a sequence of them (user 2026-12-18)
    # ImGee's "menu strip" is imgee's menu bar; its menus are imgee.menu (user decision 2026-12-18)
    "ImGui::BeginMenuStrip": {"name": "begin_menu_bar"},
    "ImGui::EndMenuStrip": {"name": "end_menu_bar"},
    "ImGui::BeginStripMenu": {"name": "begin_menu", "rename": {"anchor_override": "anchor", "align_override": "align"},
                              "none": {"anchor_override": "ImGuiPopupAnchor", "align_override": "ImGuiPopupAlign"}},
    "ImGui::EndStripMenu": {"name": "end_menu"},
    "ImGui::OpenPopupAtItem": {"none": {"anchor_gap_y": "float"}},    # None: C++ FLT_MAX = the global default (user 2026-12-24)
    "ImGui::IsMenuStripOpen": {"name": "is_menu_bar_open"},
    "ImGui::GetMenuStripLastPopupSize": {"name": "get_menu_bar_last_popup_size"},
    "ImGui::Markdown::CalcTextSize": {"rename": {"markdown_text": "text", "md_config": "config"}},
    "ImGui::SetImGeeDemoTab": {"rename": {"tab_index_0_based": "index"}},
}


# Enum members whose Python name is not the mechanical one: C++ member -> Python name.
ENUM_MEMBERS = {
    "ImGuiKnobFlags_NoDetente": "no_detent",     # English spelling, as has_off_detent (2026-12-16)
}


# ---- how each SHAPES entry is generated --------------------------------------------------------------
# "overloads": every remaining form is bound under the one name, in this order (regexes on the C++
#     signature; unmatched forms last); "drop" removes forms; "rename" renames parameters;
#     "defaults" gives parameters a C++ default.
# (Every bool value parameter takes any Python object by its truth -- model.map_param -- so a bool / int overload
#     pair needs no "_int" name: pick the bool* form only. "truthy": [names] is still accepted, as a no-op.)
# "pick": the named C++ overloads only, each as its own Python function: [(python name, regex[, opts]), ...];
#     opts {"omit": [names]}: pointer outputs this function does not return (C++ gets nullptr);
#     "order" lists the Python parameter order, "anyid" parameters take str or int.
# "hand": written by hand in cpp/hand.cpp.
_SIZE = {"size_arg": "size"}
_MENU_PICK = lambda n: {"mode": "pick", "forms": [(n, r"bool \* p_selected"), (n + "_simple", r"bool selected")]}

SHAPE_IMPL = {
    "ImGui::TimedTooltip::EndStationaryTooltip": {"mode": "hand"},
    "ImGui::EndZoomedViewport": {"mode": "hand"},
    "ImGui::Badge": {"mode": "hand"},
    "ImGui::Pill": {"mode": "hand"},
    "ImGui::Kbd": {"mode": "hand"},
    **{f"ImGui::Markdown::{n}": {"mode": "hand"} for n in ("Text", "TextLink", "Button")},
    "ImGui::TimedTooltip::TextMDProxy": {"mode": "hand"},
    "ImGui::CycleItemOnMouseWheel": {"mode": "overloads", "drop": [r"bool \* v"], "order": [r"min_idx"],
                                     "rename": {"current_idx": "v", "min_idx": "v_min", "max_idx": "v_max"}},
    "ImGui::ToggleItemOnMouseWheel": {"mode": "overloads", "drop": [r"ImGuiMouseCursor_ hover_cursor,"]},
    "ImGui::MouseWheelCheckbox": {"mode": "pick", "forms": [("checkbox", r"bool only_over_box = true, ImGuiMouseCursor hover_cursor")]},  # renamed (user 2026-12-17)
    "ImGui::ToggleButton": {"mode": "pick", "rename": _SIZE, "forms": [
        ("toggle_button", r"bool \* v, const ImVec2 & size_arg = .*, const char \*const\[\] item_tooltips")]},
    "ImGui::ToggleButtons": {"mode": "pick", "rename": {"button_size": "size"}, "forms": [
        ("toggle_buttons", r"bool \* v, .*out_hovered_item", {"omit": ["out_hovered_item"]}),
        ("toggle_buttons_ex", r"bool \* v, .*out_hovered_item")]},
    "ImGui::RadioButtonLink": {"mode": "overloads", "order": [r"bool active"], "name": "radio_button"},
    "ImGui::SelectableLink": {"mode": "pick", "forms": [("selectable", r"bool \* p_selected")],
                              "rename": {"p_selected": "selected"}},
    # the one imgee menu item (user 2026-12-17); the pointer form only, with defaults, so menu_item(label)[0] is the
    # value form (user 2026-12-18)
    "ImGui::MenuItemLink": {"mode": "pick", "forms": [("menu_item", r"bool \* p_selected")],
                            "defaults": {"shortcut": "nullptr", "p_selected": "false"}, "rename": {"p_selected": "selected"}},
    "ImGui::DocumentViewer": {"mode": "overloads", "order": [r"DocumentViewerState &"],
                              "rename": {"markdown_text": "text"}},
    "ImGui::CopyLastItemButton": {"mode": "pick", "forms": [("copy_last_item_button", r"const char \* fallback_text")],
                                  "defaults": {"fallback_text": "nullptr"}, "rename": {"str_id": "label"}},
}

# Bound by hand in cpp/hand.cpp (the generator skips them; gen_imgee.py checks hand.cpp has each).
HAND = {
    "ImGui::TimedTooltip::BeginStationaryTooltip":
        "a str id must hash to the same ImGuiID at begin and end, and begin switches window (ImGui asserted)",
    "ImGui::TimedTooltip::BeginStationaryTooltipProxy": "as begin_stationary_tooltip",
    "ImGui::TimedTooltip::EndStationaryTooltip": "as begin_stationary_tooltip",
    "ImGui::EndZoomedViewport": "state=None calls the no-argument form",
    "ImGui::TimedTooltip::SetDefaultTooltipConfig": "ImGee keeps the pointer: the binding owns a copy",
    "ImGui::TimedTooltip::GetDefaultTooltipConfig": "returns the copy set_default_tooltip_config() keeps",
    "ImGui::OpenFileDialog": "-> (is_open, filepath): the C++ result dropped (filepath is a str exactly when a file "
        "was picked, else None) (user 2026-12-18)",
    "ImGui::SaveFileDialog": "as open_file_dialog",
    "ImGui::SetFontRole": "assigning fonts yourself turns imgee's automatic fonts off for the window (user 2026-12-21)",
    "ImGui::ClearFontRoles": "as set_font_role",
    "ImGui::TextLink": "one text link for Python (user decision 2026-12-17): Dear ImGui's TextLink, color= for\n"
        "        ImGuiCol_TextLink, url= opened via open_url, external=True adds ExternalTextLink's icon",
    "ImGui::Badge": "one badge (user decision 2026-12-23): badge(text=None, colors=BadgeVariant | Color | (bg, fg),\n"
        "        icon=str | int | None, icon_size=None, rounding=None) over every Badge and BadgeNamed form; a str icon\n"
        "        is a registered image (first) or a vector icon, else ValueError",
    "ImGui::Pill": "as badge, without rounding (always round); replaces every Pill and PillNamed form",
    "ImGui::Kbd": "kbd(key_label, colors=None) over every Kbd form; None (or pair items None): the theme's key cap colors\n"
        "        (user 2026-12-23)",
    "ImGui::TimedTooltip::SetHostHoverlessPointerCallback": "a Python callable behind ImGee's bool(*)() pointer (VR in\n"
        "        X-Plane, user decision 2026-12-24); None unregisters",
    "ImGui::TimedTooltip::GetHostHoverlessPointerCallback": "returns the Python callable, or None",
    "ImGui::TimedTooltip::IsHostHoverlessPointer": "as set_host_hoverless_pointer_callback (bound with it)",
    "ImGui::TimedTooltip::Text": "wrap=True (False: TextUnformatted), toggle_on_click=None (True: TextLink; False:\n"
        "        ToggleOnClick(false) first), then config (user decisions 2026-12-24)",
    "ImGui::TimedTooltip::TextMD": "as text: TextMDUnformatted, TextMDLink",
    "ImGui::TimedTooltip::TextProxy": "as text, for any item: str_id, is_hovered, text, wrap, toggle_on_click, is_clicked\n"
        "        (both plain bools, the caller's), config (user decisions 2026-12-24, 2026-12-26)",
    "ImGui::TimedTooltip::TextMDProxy": "as text_proxy, Markdown",
    "ImGui::TimedTooltip::SetHostWindowMovingCallback": "as set_host_hoverless_pointer_callback (user 2026-12-24)",
    "ImGui::TimedTooltip::GetHostWindowMovingCallback": "returns the Python callable, or None",
    "ImGui::TimedTooltip::IsHostWindowMoving": "as set_host_window_moving_callback (bound with it)",
    "ImGui::SetDiscreteWheelMinIntervalCallback": "a Python callable behind ImGee's float(*)() pointer (VR wand\n"
        "        ratchet in X-Plane, user 2026-12-24); None unregisters",
    "ImGui::GetDiscreteWheelMinIntervalCallback": "returns the Python callable, or None",
    "ImGui::SetDefaultPopupAnchorGap": "gap_y=None stores ImGee's FLT_MAX (flush), as anchor_gap_y elsewhere (user\n"
        "        2026-12-24)",
    "ImGui::GetDefaultPopupAnchorGap": "FLT_MAX (flush) returns None",
    "ImGui::Markdown::Text": "wrap=True (TextWrapped, within imgui.push_text_wrap_pos() if set; False: one line for each\n"
        "        line, whatever the config says), config (user decision 2026-12-26)",
    "ImGui::Markdown::TextLink": "as markdown.text",
    "ImGui::Markdown::Button": "one parameter order for the two C++ forms",
    "ImGui::IconButton": "icon_button(label, icon_name, size=None, icon_on_right=False, tooltip=None, icon_color=None)\n"
        "        over IconButton (no visible text: \"##id\") and ButtonIcon (text + icon) (user decision 2026-12-23)",
}

# const char* parameters ImGee keeps (not copies): the binding interns the string for the process.
RETAIN_STRINGS = {
    "ImGui::SetDefaultResetButtonLabel": ["reset_label", "restore_label"],
    "ImGui::SetDefaultRestoreButtonLabel": ["restore_label"],
    "ImGui::SetDefaultPulldownCaret": ["down_caret", "up_caret"],
}

# Struct fields whose C++ sentinel reads and writes as None in Python: "Struct::field" -> the sentinel.
NONE_FIELDS = {
    "ImGui::MenuStripConfig::anchorGapY": "FLT_MAX",     # None: the global popup anchor gap (user 2026-12-24)
}

# Functions that need no current ImGui context (process-wide settings, registries, pure helpers).
# Everything else first checks for one (pgee::enter()) and raises RuntimeError without.
NO_CONTEXT = [
    r"^ImGui::(Set|Get)DynamicCursorsEnabled$", r"^ImGui::(Set|Get)(WheelGestureLockCooldown|DiscreteWheelMinInterval)$",
    r"^ImGui::(Set|Get)ResetButtonUndoEnabled$", r"^ImGui::(Set|Get)Default\w*(Label|Caret\w*|ArrowStyle)$",
    r"^ImGui::SetDefaultToggleButton(Scale|Colors)$", r"^ImGui::(Set|Get)ImGeeDemo\w+$", r"^ImGui::ToggleResetImGeeDemoZoom$",
    r"^ImGui::TimedTooltip::(Set|Get)\w*(FontScalePolicy)$", r"^ImGui::Register\w+$", r"^ImGui::Markdown::Register\w+$",
    r"^ImGui::(MakeMarkdownHeadingSlug|ParseMarkdownToc|NormalizeIconName|IsVectorIcon)$",
    r"^ImGui::(OpenURL|OpenDocument)$", r"^ImGui::(Set|Get)MouseWheelAutoDefeat$",
    # process-wide tooltip config, and plain arithmetic on a state object: usable before any window exists (2026-12-21)
    r"^ImGui::TimedTooltip::GetCurrentTooltipConfig$", r"^ImGui::(Set|Step|Reset)ViewportZoom$",
    r"^ImGui::(Set|Get)DefaultCheckboxScale$",                     # 1.7.2: process-wide default
]

# Submodules (C++ sub-namespaces) and their docstrings.
MODULE_DOCS = {
    "timed_tooltip": "ImGui::TimedTooltip: stationary, dwell-timed tooltips (plain text and Markdown).",
    "markdown": "ImGui::Markdown: ImGee's Markdown renderer (CommonMark, GFM tables and callouts, inline tags).",
}
# C++ namespace aliases: python attribute -> module it names.
MODULE_ALIASES = {"md": "markdown"}
# C++ type aliases: python attribute -> (module, class name).
TYPE_ALIASES = {"timed_tooltip.Config": ("timed_tooltip", "TooltipConfig"), "markdown.Config": ("", "MarkdownConfig")}
# Structs bound although no function takes them.
EXTRA_STRUCTS: list[str] = []

# C++ run when a Python-made struct is constructed (holder classes only), before its strings are repointed.
# MarkdownConfig: ImGee draws its code-block Copy button disabled unless setClipboardTextFn is set (a compile-time
# check that ignores ImGui's platform clipboard hooks, which xp_imgui sets for every window).
# And its link and image tooltips are drawn only when tooltipCallback is set (as cpp/runtime.cpp's default config has it).
STRUCT_INIT = {"MarkdownConfig": "setClipboardTextFn = &pgee::markdown_clipboard_marker; "
                                 "tooltipCallback = &ImGui::defaultMarkdownTooltipCallback;"}

# Python names for ImGee structs (C++ name -> Python name; user decision 2026-12-18).
STRUCT_NAMES = {"MenuStripConfig": "MenuBarConfig", "MenuStripState": "MenuBarState"}

# Stubs for what hand.cpp binds (module -> lines), merged into the generated .pyi files.
HAND_STUBS = {
    "": '''
def set_discrete_wheel_min_interval_callback(fn: Callable[[], float] | None) -> None:
    """fn() returns the minimum seconds between steps of choice controls for the window being drawn (e.g. 0.4 for a
    VR laser wand, 0 otherwise); used while set_discrete_wheel_min_interval() is automatic (< 0). None unregisters it."""
def get_discrete_wheel_min_interval_callback() -> Callable[[], float] | None:
    """The callable set_discrete_wheel_min_interval_callback() registered, or None."""
def get_default_popup_anchor_gap() -> float | None:
    """The vertical gap in pixels between an item and its anchored popup, used when none is given; None: flush."""
def set_default_popup_anchor_gap(gap_y: float | None) -> None:
    """Set the default vertical gap in pixels between an item and its anchored popup (None: flush)."""
def register_memory_image(name: str, data: bytes) -> tuple[bool, int, int]:
    """Register PNG/JPEG/BMP/GIF/TGA bytes as `name` -> (ok, width, height). Usable as ![alt](name) in
    Markdown, icon=name on badges and pills, and with image(name)."""
def unregister_memory_image(name: str) -> None: ...
def has_memory_image(name: str) -> bool: ...
def memory_image_names() -> list[str]:
    """The names registered with register_memory_image, sorted."""
def vector_icon_names() -> list[str]:
    """ImGee's vector icon names, in canonical spelling (read from ImGui::IsVectorIcon when the bindings are
    generated). is_vector_icon() also accepts aliases of them, such as 'cog', 'fa-gear' or '⚙'."""
def image(name: str, size: ImVec2Like | None = None) -> bool:
    """imgui.image() of a registered memory image; False if `name` is not registered."""
def load_fonts(size: float | None = None) -> bool:
    """ImGee's Roboto fonts -- bold, italic, bold-italic, monospace, and small (0.85 x size), title (1.25 x),
    bold_large (1.5 x) and heading3 (1.12 x) -- loaded into the current window's font atlas and set as its font roles. size: pixels (None:
    the current font size). False if a font file is missing.
    Also done automatically by the first imgee call in a frame, in a window that has no font roles."""
def set_font_role(role: ImFontRole, font: ImFont) -> None:
    """ImGui::SetFontRole (extensions/Typography/imgui_font_roles.h)"""
def clear_font_roles() -> None:
    """ImGui::ClearFontRoles (extensions/Typography/imgui_font_roles.h)"""
def live_contexts() -> int:
    """Diagnostic: the number of ImGui contexts imgee keeps state for."""
def end_zoomed_viewport(state: ZoomableViewportState | None = None) -> None:
    """ImGui::EndZoomedViewport (extensions/Viewport/imgui_zoomable_viewport.h)."""
def open_file_dialog(title: str, is_open: bool | int, starting_dir: str = ".", extensions: str | Sequence[str] | None = None, confirm_label: str = "Open", restrict_to_starting_dir: bool = False) -> tuple[bool, str | None]:
    """A file chooser in the current window; call it every frame with your is_open flag (False: nothing drawn).
    Returns (is_open, filepath): (True, None) while open; (False, path) when a file is picked; otherwise (False, None).
    restrict_to_starting_dir: the user cannot browse above starting_dir."""
def save_file_dialog(title: str, is_open: bool | int, starting_dir: str = ".", default_filename: str = "", extensions: str | Sequence[str] | None = None, confirm_label: str = "Save", restrict_to_starting_dir: bool = False) -> tuple[bool, str | None]:
    """As open_file_dialog, choosing a file name to save to."""
class LinkClickResult:
    """What ImGee's link widgets return (button, small_button, menu_item, the markdown text links). Testing it
    (`if`, `bool()`, `not`) gives whether it was clicked AND marks the click as handled. Never tested (a bare
    statement), a click shows the timed tooltip that follows the widget at once, and a second click hides it."""
    @property
    def clicked(self) -> bool:
        """Whether the button was clicked, without marking the click as handled."""
    def __bool__(self) -> bool: ...
def button(label: str, size: ImVec2Like | None = None) -> LinkClickResult:
    """imgui.button with a hand cursor (ImGui::ButtonLink); see LinkClickResult for the tooltip behaviour."""
def small_button(label: str) -> LinkClickResult:
    """imgui.small_button with a hand cursor (ImGui::SmallButtonLink); see LinkClickResult."""
# Context managers (imgee/__init__.py): each yields what its begin call returned, and always makes the end call.
def anchored_popup(str_id: str, flags: int = 0, opaque_popup: bool = True, clamp_to_viewport: bool = True) -> AbstractContextManager[bool]:
    """with imgee.anchored_popup(id) as opened: begin_anchored_popup() ... imgui.end_popup()."""
def menu_bar(str_id: str, config: MenuBarConfig | None = None, state: MenuBarState | None = None) -> AbstractContextManager[bool]:
    """with imgee.menu_bar(id): begin_menu_bar() ... end_menu_bar() (the body always runs)."""
def menu(label: str, tooltip_md: str | None = None, enabled: bool = True, width: float = 0.0, anchor: PopupAnchor | None = None, align: PopupAlign | None = None) -> AbstractContextManager[bool]:
    """with imgee.menu(label) as opened: begin_menu() ... end_menu()."""
def text_link(label: str, url: str | None = None, color: Color | None = None, external: bool = False) -> bool:
    """A text link (Dear ImGui's TextLink): True when clicked, then opens `url` (see open_url) if given.
    color=None: the theme's link color. external=True: ImGee's external-link icon after the text."""
def badge(text: str | None = None, colors: BadgeVariant | Color | tuple[Color, Color] = BadgeVariant.default, icon: str | int | None = None, icon_size: ImVec2Like | None = None, rounding: float | None = None) -> None:
    """A small label (ImGui::Badge, ImGui::BadgeNamed). colors: a BadgeVariant, a background Color (the text is then
    black or white), or (background, text) Colors. icon: a registered image name (register_memory_image; its own size
    when icon_size is None), one of ImGee's vector icon names (is_vector_icon), or a texture id; an unknown name raises
    ValueError. text=None with an icon: an icon-only badge. rounding=None: the theme's."""
def pill(text: str | None = None, colors: BadgeVariant | Color | tuple[Color, Color] = BadgeVariant.default, icon: str | int | None = None, icon_size: ImVec2Like | None = None) -> None:
    """A fully rounded badge (ImGui::Pill, ImGui::PillNamed): as badge."""
def icon_button(label: str, icon_name: str, size: ImVec2Like | None = None, icon_on_right: bool = False, tooltip: str | None = None, icon_color: Color | None = None) -> bool:
    """A button with one of ImGee's vector icons (ImGui::IconButton, ImGui::ButtonIcon); True when clicked. label:
    text shown beside the icon, with an optional ##id; with no visible text ("##id") an icon-only square button,
    whose icon grows with size. icon_on_right: the icon after the text."""
def kbd(key_label: str, colors: BadgeVariant | Color | tuple[Color | None, Color | None] | None = None) -> None:
    """A keyboard key cap (ImGui::Kbd). colors: None (the theme's key cap colors), a BadgeVariant, a background Color,
    or (background, text) Colors, either of which may be None (the theme's)."""
''',
    "markdown": '''
def text(text: str, wrap: bool = True, config: MarkdownConfig | None = None) -> None:
    """ImGui::Markdown::Text / TextWrapped: draw Markdown at the cursor. wrap=False: lines are never wrapped, whatever
    config.wrap_width says."""
def text_link(text: str, wrap: bool = True, config: MarkdownConfig | None = None) -> LinkClickResult:
    """ImGui::Markdown::TextLink / TextWrappedLink: as text(), the whole text clickable; see LinkClickResult."""
def button(label: str, tooltip_markdown: str = "", size: ImVec2Like | None = None, tooltip_wrap_width: float = 400.0, tooltip_allowed: bool = True) -> bool:
    """ImGui::Markdown::Button: a button with a Markdown label, and tooltip."""
''',
    "timed_tooltip": '''
def begin_stationary_tooltip(str_id: str | int, toggle_on_click: bool | None = None, is_clicked: bool | None = None,
                             config: TooltipConfig | None = None) -> bool:
    """ImGui::TimedTooltip::BeginStationaryTooltip: when True, draw the content, then call
    end_stationary_tooltip() with the same id. toggle_on_click: as text(); is_clicked: None, imgui.is_item_clicked()."""
def begin_stationary_tooltip_proxy(str_id: str | int, is_hovered: bool, toggle_on_click: bool = False,
                                   is_clicked: bool = False, config: TooltipConfig | None = None) -> bool:
    """ImGui::TimedTooltip::BeginStationaryTooltipProxy. toggle_on_click, is_clicked: as text_proxy()."""
# Context managers (imgee/__init__.py): yield what the begin call returned; end_stationary_tooltip() after a True one.
def stationary_tooltip(str_id: str | int, toggle_on_click: bool | None = None, is_clicked: bool | None = None,
                       config: TooltipConfig | None = None) -> AbstractContextManager[bool]:
    """with imgee.timed_tooltip.stationary_tooltip(id) as shown: begin_stationary_tooltip() ...
    end_stationary_tooltip(); draw the content when shown is True."""
def stationary_tooltip_proxy(str_id: str | int, is_hovered: bool, toggle_on_click: bool = False,
                             is_clicked: bool = False, config: TooltipConfig | None = None) -> AbstractContextManager[bool]:
    """with imgee.timed_tooltip.stationary_tooltip_proxy(id, hovered) as shown: begin_stationary_tooltip_proxy() ...
    end_stationary_tooltip()."""
def end_stationary_tooltip(str_id: str | int | None = None) -> None:
    """ImGui::TimedTooltip::EndStationaryTooltip: None ends the most recently begun tooltip."""
def set_default_tooltip_config(config: TooltipConfig | None) -> None:
    """ImGui::TimedTooltip::SetDefaultTooltipConfig: a copy is kept (None: ImGee's built-in)."""
def get_default_tooltip_config() -> TooltipConfig | None:
    """A copy of the config set_default_tooltip_config() set, or None."""
def text(text: str, wrap: bool = True, toggle_on_click: bool | None = None, config: TooltipConfig | None = None) -> bool:
    """ImGui::TimedTooltip::Text: a tooltip for the preceding item. wrap=False: never wrapped (TextUnformatted),
    each line of text one line of the tooltip. toggle_on_click: True, a click on the item shows or hides it at once
    (TextLink); False, never; None, as the item decides (ImGee's clickable widgets do)."""
def text_md(text: str, wrap: bool = True, toggle_on_click: bool | None = None, config: TooltipConfig | None = None) -> bool:
    """ImGui::TimedTooltip::TextMD: a Markdown tooltip for the preceding item. wrap=False: never wrapped
    (TextMDUnformatted). toggle_on_click: as text()."""
def text_proxy(str_id: str | int, is_hovered: bool, text: str, wrap: bool = True, toggle_on_click: bool = False, is_clicked: bool = False, config: TooltipConfig | None = None) -> bool:
    """ImGui::TimedTooltip::TextProxy: as text(), but not tied to the previous item: str_id names the tooltip;
    is_hovered, is_clicked (a click hides it) and toggle_on_click (a click shows it at once) are yours."""
def text_md_proxy(str_id: str | int, is_hovered: bool, text: str, wrap: bool = True, toggle_on_click: bool = False, is_clicked: bool = False, config: TooltipConfig | None = None) -> bool:
    """ImGui::TimedTooltip::TextMDProxy: as text_proxy(), with Markdown text."""
def set_host_hoverless_pointer_callback(fn: Callable[[], bool] | None) -> None:
    """ImGui::TimedTooltip::SetHostHoverlessPointerCallback: fn() returns True while the pointer cannot hover (a VR
    laser wand): click-pinned tooltips then survive the cursor being cleared after a click. None unregisters it."""
def get_host_hoverless_pointer_callback() -> Callable[[], bool] | None:
    """The callable set_host_hoverless_pointer_callback() registered, or None."""
def is_host_hoverless_pointer() -> bool:
    """ImGui::TimedTooltip::IsHostHoverlessPointer: True when a callback is registered and returns True."""
def set_host_window_moving_callback(fn: Callable[[], bool] | None) -> None:
    """ImGui::TimedTooltip::SetHostWindowMovingCallback: fn() returns True while the window being drawn is moved or
    resized: tooltips close and none opens. None unregisters it."""
def get_host_window_moving_callback() -> Callable[[], bool] | None:
    """The callable set_host_window_moving_callback() registered, or None."""
def is_host_window_moving() -> bool:
    """ImGui::TimedTooltip::IsHostWindowMoving: True when a callback is registered and returns True."""
''',
}
