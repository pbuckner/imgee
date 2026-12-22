"""Descriptions for the imgee docs (docbuild.py): DESC[python name], PDESC[(name, param)], PCOMMON[param]."""

PCOMMON = {
    "label": "Label (text after ``##`` is not shown, as in ImGui)",
    "str_id": "Unique id: a ``str``, or an ``int`` ImGuiID where allowed",
    "v": "Value",
    "v_min": "Minimum", "v_max": "Maximum",
    "v_default": "Value the reset button sets",
    "v_speed": "Change per pixel dragged",
    "format": "printf format of the value, e.g. ``'%.1f ft'``",
    "flags": "ImGui flags of the underlying control",
    "wheel_step": "Change per wheel notch (0: ImGee's default)",
    "reset_tooltip": "Reset button tooltip (None: ImGee's)",
    "v_last": "Value a second click of the reset button goes back to (None: *v_default*, nothing to go back to)",
    "last_item": "Index a second click of the reset button goes back to (None: *default_item*, nothing to go back to)",
    "size": "Size in pixels, ``ImVec2`` or ``(w, h)`` (None: the widget decides; 0 on one axis: that axis only)",
    "hover_cursor": "Cursor on hover :class:`imgui_bundle.imgui.MouseCursor_` value",
    "config": "Tooltip configuration (None: the default)",
    "config_override": "Configuration for this call (None: the default)",
    "markdown_text": "Markdown text", "text": "Text",
    "items": "Choices", "current_item": "Selected index",
    "item_tooltips": "Markdown tooltips, one per choice",
    "radius": "Radius in pixels (0: from the font)",
    "thickness": "Line width in pixels (-1: automatic)",
    "color": "Color (None: the theme's)", "bg_color": "Background color (None: the theme's)",
    "bg_col": "Background color", "fg_col": "Text color (None: automatic)",
    "is_hovered": "Whether the item is hovered (e.g. ``imgui.is_item_hovered()``)",
    "consume": "True: take the wheel event (the window does not scroll)",
    "allow_mouse_wheel": "True: the mouse wheel changes the value",
    "state": "State object, kept by you between frames",
    "dst": "Style to change (None: the current one)",
    "wrap_width": "Wrap width in pixels (0: none / the window's)",
    "wrap_size": "Wrap width and maximum height, ``ImVec2`` or ``(w, h)``",
    "font_scale": "Font scale (0: the current one)",
    "tooltip_markdown": "Markdown tooltip (empty: none)",
    "tooltip_wrap_width": "Tooltip wrap width in pixels",
    "tooltip_allowed": "False: no tooltip this frame",
    "tooltip": "Tooltip (None: ImGee's; ``''``: none)",
    "tag_name": "Tag name: ``<name>...</name>`` in Markdown",
    "name": "Icon name, in any accepted spelling",
    "enabled": "False: drawn disabled",
    "wrap": "True: wrap around at the ends",
    "natural_list_order": "True: wheel down moves to a higher index",
    "duration": "Seconds *Copied!* shows",
    "text_to_copy": "Text copied on click",
    "fallback_text": "Text copied when the field is not focused",
    "id": "Item id: an ``int`` ImGuiID (``imgui.get_id(...)``)",
    "delay_frames": "Frames the mouse rests before the tooltip shows",
    "is_allowed": "False: no tooltip this frame",
    "role": "Font role (:class:`ImFontRole`)",
    "draw_list": "Draw list (``imgui.get_window_draw_list()``)",
    "pos": "Screen position in pixels, ``ImVec2`` or ``(x, y)``",
    "col": "Color",
    "anchor": "Popup position: :class:`PopupAnchor`",
    "align": "Alignment to the item: :class:`PopupAlign`",
    "popup_flags": "ImGui popup flags",
    "width": "Width in pixels (0: automatic)",
    "tooltips": "Markdown tooltips, one per choice",
    "selected": "Shown selected (checked)",
    "p_selected": "Checked state",
    "shortcut": "Shortcut text (display only)",
    "clockwise": "Sweep direction",
    "speed": "Rotation speed multiplier",
    "icon_name": "Vector icon or memory image shown with the text",
    "icon_size": "Icon size in pixels, ``ImVec2`` or ``(w, h)`` (None: from the font)",
    "icon": "Icon texture id (0: none)",
    "custom_rounding": "Corner radius in pixels (-1: ImGee's)",
    "variant": "Colors: :class:`BadgeVariant`",
    "image_name": "Registered memory image name",
    "key_label": "Key text, e.g. ``'Ctrl+C'``",
    "callback": "Called with ``(inner_text, param)`` while rendering",
    "theme_index": "Theme: :class:`DocumentViewerTheme_`",
    "v_off": "Value at the OFF position, below *v_min* (None: no OFF position)",
    "enable": "True: enabled",
    "is_open": "Dialog open (pass ``True`` to open; keep the returned value)",
    "starting_dir": "Starting folder",
    "extensions": "File types, e.g. ``'.py'`` or ``'.json;.ini'`` (None: all)",
    "title": "Dialog title",
    "label_off": "Text of the first (Off, 0) segment",
    "label_on": "Text of the second (On, 1) segment",
    "popup_max_height_in_items": "Popup height in items (-1: ImGui's default)",
    "popup_cursor": "Cursor over the open list",
    "default_item": "Index the reset button sets",
    "style": "Arrow style: :class:`ComboArrowStyle`",
    "scale": "Scale factor",
}

PDESC = {
    ("set_dynamic_cursors_enabled", "enabled"): "True: ImGee widgets set hover cursors",
    ("timed_tooltip.set_default_font_scale_policy", "policy"): "How tooltip text scales with the window's font",
    ("timed_tooltip.text_proxy_toggle", "id"): "Item id (``int`` ImGuiID)",
    ("timed_tooltip.text_proxy_toggle", "toggle_on_click"): "True: a click shows or hides the tooltip",
    ("timed_tooltip.text_md_proxy", "is_clicked"): "Whether the item was clicked this frame",
    ("timed_tooltip.text_md_proxy", "toggle_on_click"): "True: a click shows or hides the tooltip",
    ("set_viewport_zoom", "target_zoom"): "New zoom (clamped to *min_zoom* .. *max_zoom*)",
    ("step_viewport_zoom", "delta"): "Steps to zoom in (positive) or out (negative)",
    ("reset_viewport_zoom", "allow_undo_toggle"): "True: at the default, go back to the previous zoom",
    ("begin_zoomed_viewport", "window_flags"): "ImGui window flags of the child region",
    ("begin_zoomed_viewport", "parent_scale"): "Zoom of an enclosing zoomed region, if any",
    ("zoom_viewport_controls", "id_suffix"): "Id suffix, for several sets of controls",
    ("draw_vector_icon", "col"): "Color",
    ("draw_vector_icon", "size"): "Height in pixels",
    ("icon", "size"): "Size in pixels (0: the font size)",
    ("icon", "color"): "Color (None: the text color)",
    ("icon_button", "icon_name"): "Icon name",
    ("icon_button", "icon_color"): "Icon color (None: the text color)",
    ("button_icon", "icon_name"): "Icon name",
    ("button_icon", "icon_on_right"): "True: the icon after the text",
    ("button_icon", "icon_color"): "Icon color (None: the text color)",
    ("set_font_role", "font"): "A font in this window's atlas (``io.fonts.add_font_from_file_ttf(...)``)",
    ("register_markdown_style_tag", "default_style_params"):
        "Style words: colors (``red``, ``#ff8800``), ``bold``, ``italic``, ``mono``, ``bg=...``, ...",
    ("register_markdown_tag_alias", "format_template"): "Markdown in which ``%s`` is replaced by the tag's text",
    ("image_named", "name"): "Name of a registered memory image",
    ("image_named", "uv0"): "Texture coordinate of the top left corner",
    ("image_named", "uv1"): "Texture coordinate of the bottom right corner",
    ("image_named", "tint_col"): "Tint color",
    ("image_named", "border_col"): "Border color (transparent: none)",
    ("set_wheel_gesture_lock_cooldown", "cooldown_sec"): "Seconds of wheel silence ending a gesture (0: no lock)",
    ("set_discrete_wheel_min_interval", "seconds"): "Minimum seconds between steps (0: off; < 0: automatic)",
    ("adjust_item_on_mouse_wheel", "step"): "Change per notch (0: 2% of the range)",
    ("adjust_item_on_mouse_wheel", "set_cursor"): "True: show a resize cursor over the item",
    ("adjust_item_on_mouse_wheel_int", "step"): "Change per notch",
    ("adjust_item_on_mouse_wheel_int", "set_cursor"): "True: show a resize cursor over the item",
    ("cycle_item_on_mouse_wheel", "v"): "Current index",
    ("cycle_item_on_mouse_wheel", "v_min"): "Lowest index", ("cycle_item_on_mouse_wheel", "v_max"): "Highest index",
    ("cycle_item_on_mouse_wheel", "item_count"): "Number of choices",
    ("toggle_item_on_mouse_wheel", "v"): "Current state",
    **{(n, "v_default"): "Value the reset button sets (None: no reset button)"
       for n in ("slider", "slider_int", "slider_percent", "drag", "drag_int", "knob")},
    ("combo", "default_item"): "Index the reset button sets (None: no reset button)",
    ("combo", "wrap"): "True: the wheel wraps at the ends",
    ("knob", "reset_tooltip"): "Ignored: ImGee's knob shows no reset tooltip",
    **{(n, "reset_tooltip"): "Reset button tooltip (None: ImGee's; ignored without *v_default*)"
       for n in ("slider", "slider_int", "slider_percent", "drag", "drag_int", "combo")},
    ("toggle_item_on_mouse_wheel", "only_over_box"): "True: only over the item's box",
    ("checkbox", "only_over_box"): "True: only over the box, not the label",
    ("set_reset_button_undo_enabled", "enabled"): "False: reset only (no restore on a second click)",
    ("set_default_reset_button_label", "reset_label"): "Reset button text (None: ImGee's vector arrow)",
    ("set_default_reset_button_label", "restore_label"): "Restore button text (None: ImGee's vector arrow)",
    ("set_default_restore_button_label", "restore_label"): "Restore button text (None: ImGee's vector arrow)",
    ("reset_button", "is_modified"): "Value differs from its default (False: dimmed)",
    ("reset_button", "width"): "Width in pixels (0: square)",
    ("reset_button", "abutting"): "True: joined to the preceding control",
    ("reset_button", "reset_label"): "Text instead of the reset arrow",
    ("reset_button", "is_restore_mode"): "True: the restore arrow (second click of the A/B toggle)",
    ("reset_button", "restore_label"): "Text instead of the restore arrow",
    ("set_default_pulldown_caret", "down_caret"): "Caret when closed (None: ImGee's vector arrow)",
    ("set_default_pulldown_caret", "up_caret"): "Caret when open (None: as *down_caret*)",
    ("draw_pulldown_arrow", "dir"): "Direction, an ``imgui.Dir`` value",
    ("draw_pulldown_arrow", "font_size"): "Size, as a font size in pixels",
    ("draw_pulldown_arrow", "pos"): "Top left corner, in screen pixels",
    ("open_popup_at_pos", "pos"): "Screen position, ``ImVec2`` or ``(x, y)``",
    ("begin_menu_bar", "state"): "State (None: ImGee keeps one per id); must live until :func:`end_menu_bar`",
    ("begin_menu_bar", "config"): "Strip layout (None: the default :class:`MenuBarConfig`)",
    ("begin_menu", "tooltip_md"): "Markdown tooltip of the menu trigger",
    ("begin_menu", "anchor"): "Where this menu opens: a :class:`PopupAnchor` (None: the menu bar's)",
    ("begin_menu", "align"): "Alignment to its trigger: a :class:`PopupAlign` (None: the menu bar's)",
    ("select_pulldown", "wrap"): "True: the wheel wraps at the ends",
    ("markdown.select_pulldown", "wrap"): "True: the wheel wraps at the ends",
    ("set_default_toggle_button_colors", "col_on"): "Track :ref:`imgee-color` when on (None: the theme's)",
    ("set_default_toggle_button_colors", "col_off"): "Track :ref:`imgee-color` when off (None: the theme's)",
    ("set_default_toggle_button_colors", "col_thumb"): "Thumb :ref:`imgee-color` (None: the theme's)",
    ("open_popup_at_item", "anchor"): "Popup position: :class:`PopupAnchor` (e.g. above or below item, or auto)",
    ("open_popup_at_item", "align"): "Alignment to the item: :class:`PopupAlign` (e.g., left, right, center relative the item, or auto)",
    ("open_popup_at_item", "popup_flags"): "ImGui popup flags (:class:`imgui_bundle.imgui.PopupFlags_`)",
    ("open_popup_at_pos", "popup_flags"): "ImGui popup flags (:class:`imgui_bundle.imgui.PopupFlags_`)",
    ("radio_button", "active"): "This button is selected",
    ("radio_button", "v"): "Current value of the group",
    ("radio_button", "v_button"): "This button's value",
    ("attach_item_cursor", "cursor"): "Cursor over the preceding item :class:`imgui_bundle.imgui.MouseCursor_` value",
    ("draw_pulldown_arrow", "col"): ":Ref:`Imgee-Color`",
    ("spinner", "color"): ":Ref:`Imgee-Color` of line (None: the theme's)",
    ("radial_timer", "color"): ":Ref:`Imgee-Color` of line (None: the theme's)",
    ("radial_timer", "bg_color"): "Background :ref:`imgee-color` (None: the theme's)",
    ("countdown_timer", "color"): ":Ref:`Imgee-Color` (None: the theme's)",
    ("countdown_timer", "bg_color"): "Background :ref:`imgee-color` (None: the theme's)",
    ("open_url", "url"): "Web address or local document path",
    ("parse_markdown_toc", "markdown"): "Markdown text",
    ("parse_markdown_toc", "max_heading_level"): "Deepest heading level included",
    ("apply_document_viewer_theme", "transparent_hud"): "True: a see-through window background",
    ("apply_document_viewer_theme", "window_opacity"): "Window background opacity, 0.0 to 1.0",
    ("jump_to_document_heading", "toc_index"): "Index into ``state.toc``",
    ("jump_to_document_anchor", "anchor_or_slug"): "Heading slug, with or without ``#``",
    ("step_document_search_match", "delta"): "+1: next match; -1: previous match",
    ("radial_timer", "fraction_remaining"): "Fraction of the dial filled, 0.0 to 1.0",
    ("countdown_timer", "current_sec"): "Seconds remaining",
    ("countdown_timer", "max_sec"): "Seconds of the full dial",
    ("knob_ex", "v_min"): "Minimum value", ("knob_ex", "v_max"): "Maximum value",
    ("knob_ex", "v_default"): "Value restored by a double-click",
    ("knob", "v_min"): "Minimum value",
    ("knob_dimmer", "v_min"): "Lowest value above the OFF position",
    ("knob_dimmer", "v_default"): "Value restored by a double-click",
    ("knob_percent", "v_default"): "Value restored by a double-click",
    ("file_picker_combo", "current_file"): "Selected file (``''``: none)",
    ("file_picker_combo", "directory"): "Folder whose files are listed",
    ("save_file_dialog", "default_filename"): "File name offered",
    ("open_file_dialog", "confirm_label"): "Confirm button label (empty: ``Open``)",
    ("save_file_dialog", "confirm_label"): "Confirm button label (empty: ``Save``)",
    ("set_imgee_demo_tab", "index"): "Tab, 0 to 7",
    ("set_imgee_demo_theme", "theme_index"): "0 Charcoal, 1 Rusty, 2 ImGui Dark, 3 ImGui Classic, 4 Paper Light",
    ("set_imgee_demo_zoom", "zoom"): "Content zoom, 0.75 to 2.0",
    ("show_imgee_demo_content", "host_supports_transparency"):
        "False: an opaque backdrop (e.g. a popped-out window)",
    ("show_imgee_demo_window", "p_open"): "None: no close box; bool: a close box (keep the returned value)",
    ("markdown.delayed_tooltip_md", "wrap_width"): "Tooltip wrap width in pixels",
    ("delayed_tooltip_md", "wrap_width"): "Tooltip wrap width in pixels",
}
for _n in ("markdown.calc_markdown_size", "markdown.calc_size", "markdown.calc_text_size", "calc_markdown_size"):
    PDESC[(_n, "wrap_width")] = "Wrap width in pixels (0: no wrapping)"

RTEXT = {          # the whole :return: text, replacing the generated one
    "spinner": "True if drawn (False while window is collapsed or the widget is out of view.)",
}
RDESC = {          # added after the :return: types
    "timed_tooltip.text": "True while the tooltip is shown",
}
DOC_ALIASES = {    # documented as aliases though C++ defines them separately (same thing, other parameter names)
}
RNAMES = {         # names of the returned values, in order, where the derived ones read badly (None: keep)
    **{n: ["clicked"] for n in ("menu_item", "selectable")},
    "open_file_dialog": ["chosen"], "save_file_dialog": ["chosen"],
}

DEFAULTS = {}

D = {}

# ---- overview (imgee.h) ------------------------------------------------------------------------------
D["set_dynamic_cursors_enabled"] = """\
ImGee widgets change the mouse cursor while hovered -- a hand over links and buttons, a resize arrow over knobs
and sliders. This turns that on or off for *every* window: it is one global switch, not per window.

(A window shows these cursors only while its own cursor handling is on; see :meth:`xp_imgui.Window.setCursorHandling`.)"""
D["get_dynamic_cursors_enabled"] = "Whether ImGee widgets set their hover cursors (see :func:`set_dynamic_cursors_enabled`)."

# ---- themes ------------------------------------------------------------------------------------------
D["style_colors_charcoal"] = "Apply ImGee's *Charcoal* theme: a modern slate / graphite flight-deck palette. It is ImGee's default."
D["style_colors_rusty"] = "Apply ImGee's *Rusty* theme: warm aviation bronze and terracotta."
D["style_colors_paper_light"] = "Apply ImGee's *Paper Light* theme: a warm, low-glare light palette for daytime reading."

# ---- badges ------------------------------------------------------------------------------------------
D["badge"] = """\
A small rounded label, sized to its text. The first form colors it with a :class:`BadgeVariant`; the second with
your own colors; the third draws only an icon image::

  imgee.badge("ONLINE", imgee.BadgeVariant.success, icon_name="check")
  imgee.badge("CUSTOM", (0.9, 0.7, 0.1, 1.0), fg_col=(0, 0, 0, 1))"""
D["pill"] = "As :func:`badge`, fully rounded at the ends."
D["badge_named"] = "A badge showing a registered memory image (see :func:`register_memory_image`), with optional text."
D["pill_named"] = "As :func:`badge_named`, fully rounded at the ends."
D["kbd"] = """\
A keyboard key cap, e.g. ``imgee.kbd("Ctrl+C")``. Color it with a :class:`BadgeVariant`, or with your own colors;
without either it uses the theme's key cap colors."""
D["tag"] = "A label with square-ish corners, e.g. for categories; otherwise as :func:`badge`."

# ---- icons ------------------------------------------------------------------------------------------
D["is_vector_icon"] = "True if *name* (in any accepted spelling) is one of ImGee's vector icons."
D["draw_vector_icon"] = "Draw an icon into a draw list, at *pos*. Returns False if *name* is not an icon."
D["icon"] = "Draw an icon as an ImGui item, at the cursor, like ``imgui.text()``."
D["icon_button"] = "A square button showing only an icon. Returns True when clicked."
D["button_icon"] = "A button with an icon and text. Returns True when clicked."

# ---- tooltips ----------------------------------------------------------------------------------------
TT = "timed_tooltip."
D[TT + "text"] = "A plain-text tooltip for the preceding item."
D[TT + "text_unformatted"] = "As :func:`text`, for preformatted text such as a traceback (never wrapped)."
D[TT + "text_md"] = "A Markdown tooltip for the preceding item."
D[TT + "text_md_unformatted"] = "As :func:`text_md`."
D[TT + "text_md_link"] = """\
As :func:`text_md`; in addition, clicking the item shows or hides the tooltip at once. Useful on
small ``(i)``-style information links."""
D[TT + "text_link"] = "As :func:`text`; in addition, clicking the item shows or hides the tooltip at once."
D[TT + "timed_tooltip_md"] = "As :func:`text_md`."
D[TT + "text_proxy"] = """\
A tooltip for any item: you give its id and whether it is hovered. For example, for a disabled item, which ImGui
does not report as hovered::

  imgui.begin_disabled(not self.can_revert)
  imgui.button("Revert")
  imgui.end_disabled()
  imgee.timed_tooltip.text_proxy("##revert_tip", imgui.is_item_hovered(imgui.HoveredFlags_.allow_when_disabled),
                                 "Back to the last saved version")"""
D[TT + "text_proxy_toggle"] = "As :func:`text_proxy`, optionally shown or hidden by clicking."
D[TT + "text_md_proxy"] = "As :func:`text_proxy`, with Markdown text."
D[TT + "toggle_on_click"] = """\
Make the preceding item show its tooltip at once when clicked, and hide it on the next click (hovering still
shows it after the usual delay)::

  imgui.button("Engine")
  imgee.timed_tooltip.toggle_on_click()
  imgee.timed_tooltip.text("N1 92%, EGT 640")"""
PDESC[(TT + "toggle_on_click", "enable")] = "False: clicking does not show the tooltip"
D[TT + "clear_active_tooltip"] = "Close any tooltip shown in the current window."
D[TT + "get_current_tooltip_config"] = """\
A copy of the configuration in use: the one set with :func:`set_default_tooltip_config`, or ImGee's built-in one.
Change the copy and pass it to a tooltip, or set it as the default."""
D[TT + "get_default_font_scale_policy"] = "How tooltips scale their text with the window's font (:class:`TooltipFontScalePolicy`)."
D[TT + "set_default_font_scale_policy"] = "Set how tooltips scale their text with the window's font."
for _n in ("text", "text_link"):
    D[f"timed_tooltip.markdown.{_n}"] = f"As :func:`text_md{'_link' if 'link' in _n else ''}` (``ImGui::TimedTooltip::Markdown``)."
    D[f"markdown.timed_tooltip.{_n}"] = f"As :func:`timed_tooltip.text_md{'_link' if 'link' in _n else ''}` (``ImGui::Markdown::TimedTooltip``)."

# ---- markdown ----------------------------------------------------------------------------------------
D["text_md"] = "Render Markdown at the cursor: as :func:`markdown.text`."
D["text_wrapped_md"] = "Render Markdown, wrapped at the window's edge: as :func:`markdown.text_wrapped`."
D["text_markdown"] = "As :func:`text_md`."
D["text_wrapped_markdown"] = "As :func:`text_wrapped_md`."
D["button_md"] = "As :func:`markdown.button`."
D["button_markdown"] = "As :func:`markdown.button`."
D["calc_markdown_size"] = "As :func:`markdown.calc_markdown_size`."
D["delayed_tooltip_md"] = "As :func:`markdown.delayed_tooltip_md`."
D["register_markdown_tag"] = """\
Add a custom inline tag: while Markdown renders, ``<name param>inner text</name>`` calls
``callback(inner_text, param)``, which draws with ``imgui`` / ``imgee`` calls::

  def unit(text, param):
      imgee.styled_text(f"<pill #3498db>{text}</pill> <small>{param or 'UNITS'}</small>")
  imgee.register_markdown_tag("unit", unit)          # <unit ft>35000</unit>

Errors in the callback are logged, never raised through ImGee. Tags are global: one registration serves every window."""
D["register_markdown_widget"] = "As :func:`register_markdown_tag`."
D["markdown.register_tag"] = "As :func:`register_markdown_tag`."
D["register_markdown_style_tag"] = """\
Add a style tag: ``<name>text</name>`` draws *text* with the given style, e.g.
``imgee.register_markdown_style_tag("alert", "#ff4444 bold")``."""
D["register_markdown_tag_alias"] = """\
Add a tag which expands to Markdown: ``%s`` in *format_template* is replaced by the tag's text, e.g.
``imgee.register_markdown_tag_alias("cam", "<style green bold mono>%s</style>")``."""
D["markdown.text"] = """\
Render Markdown at the cursor. With *wrap_width* (or *wrap_size*), wrap at that width; otherwise lines run as long as
they are::

  imgee.markdown.text("# Checklist\\n* **Fuel** -- both tanks\\n* <kbd>Ctrl+F</kbd> -- fuel page")"""
D["markdown.text_wrapped"] = "As :func:`text`, wrapping at the window's edge (or the given width)."
D["markdown.text_unformatted"] = "As :func:`text`."
D["markdown.text_link"] = "As :func:`text`. Returns True when a link in it is clicked (the link opens; see :ref:`imgee-links`)."
D["markdown.text_wrapped_link"] = "As :func:`text_wrapped`. Returns True when a link in it is clicked."
D["markdown.text_unformatted_link"] = "As :func:`text_link`."
D["markdown.calc_markdown_size"] = """\
The size *markdown_text* would take, without drawing it -- for example to size a window to fit its content."""
D["markdown.calc_size"] = "As :func:`calc_markdown_size`."
D["markdown.calc_text_size"] = "As :func:`calc_markdown_size`."
D["markdown.button"] = """\
A button whose label is Markdown, optionally with a Markdown tooltip::

  if imgee.markdown.button("**Run** <kbd>Ctrl+Enter</kbd>", "Run the editor's code"):
      self.run()"""
D["markdown.button_md"] = "As :func:`button`."
D["markdown.delayed_tooltip_md"] = "A Markdown tooltip for the preceding item, after the mouse rests on it for *delay_frames* frames."
D["set_mouse_wheel_auto_defeat"] = """\
True (the default): in a window which scrolls, ImGee's controls leave the mouse wheel to the window. False: the
controls always take the wheel while hovered."""
D["is_markdown_lightbox_open"] = "True while a Markdown image is shown enlarged (its lightbox is open) this frame."

# ---- typography --------------------------------------------------------------------------------------
D["set_font_role"] = """\
Use *font* for *role* in the current window: Markdown's bold, italic, code and headings, and :func:`title_text` and
friends, use the fonts given here. Set them in the window's draw callback after adding the fonts to its atlas::

  io = imgui.get_io()
  imgee.set_font_role(imgee.ImFontRole.bold, io.fonts.add_font_from_file_ttf(bold_path, 16))

Roles are kept per window, since each window has its own fonts."""
D["clear_font_roles"] = "Forget the current window's font roles."
D["get_font"] = "The font used for *role* in the current window (falling back to related roles, then the default font)."
D["push_font_role"] = "Draw with the font of *role* until :func:`pop_font_role`."
D["pop_font_role"] = "End :func:`push_font_role`."
for _n, _what in (("small", "small"), ("tiny", "tiny"), ("title", "title"), ("mono", "monospace"),
                  ("bold_italic", "bold italic")):
    D[f"{_n}_text"] = f"Text in the {_what} font role."
    D[f"{_n}_text_unformatted"] = f"As :func:`{_n}_text`."
D["styled_text"] = """\
Text with inline style tags -- colors, ``<b>``, ``<i>``, sizes (``<small>``, ``<huge>``), pills, icons -- without
the cost of full Markdown::

  imgee.styled_text("Transponder <color=green>ACTIVE</color> on <b>XPDR1</b>")"""
D["styled_text_unformatted"] = "As :func:`styled_text`."
D["styled_text_wrapped"] = "As :func:`styled_text`, wrapped at the window's edge."
D["styled_text_wrapped_unformatted"] = "As :func:`styled_text_wrapped`."
D["image_named"] = "Draw a registered memory image (see :func:`register_memory_image`), like ``imgui.image()``."

# ---- viewer ------------------------------------------------------------------------------------------
D["begin_zoomed_viewport"] = """\
Begin a scrolling region whose content is zoomed by ``state.zoom``, while everything outside it stays at 1.0x.
Always call :func:`end_zoomed_viewport`, whatever this returns, as with ``imgui.begin_child``::

  imgee.zoom_viewport_controls(self.zoom)                 # [-] 100% [+]
  if imgee.begin_zoomed_viewport("##body", self.zoom, (0, 200)):
      imgee.markdown.text_wrapped(BRIEFING)
  imgee.end_zoomed_viewport(self.zoom)"""
D["zoom_viewport_controls"] = "Draw ``[-] 100% [+]`` zoom controls for *state*. Clicking the percentage toggles between the default zoom and the last one."
D["set_viewport_zoom"] = "Set the zoom of *state*."
D["step_viewport_zoom"] = "Zoom in or out by steps of ``state.button_step``."
D["reset_viewport_zoom"] = "Back to ``state.default_zoom``."
D["document_viewer"] = """\
A complete Markdown document reader -- table of contents, find (:kbd:`Ctrl+F` / :kbd:`Cmd+F`), zoom, themes and
opacity -- for one frame. Call it every frame with the same *state*::

  self.doc = imgee.DocumentViewerState()
  self.cfg = imgee.DocumentViewerConfig()
  self.cfg.title = "Flight Manual"
  ...
  imgee.document_viewer("##manual", text, self.doc, self.cfg)

The second form keeps the state for you, but in one table shared by every window and never freed: pass your own
:class:`DocumentViewerState`."""
D["make_markdown_heading_slug"] = "The anchor slug of a heading, as Markdown links use it: ``'Getting Started'`` becomes ``'getting-started'``."
D["parse_markdown_toc"] = "The headings of *markdown* (a list of :class:`DocumentTocEntry`) and its first level-1 heading."
D["apply_document_viewer_theme"] = "Apply one of the viewer's themes to a style (the current window's by default)."
D["jump_to_document_heading"] = "Scroll the viewer to a heading of ``state.toc`` (on its next frame)."
D["jump_to_document_anchor"] = "Scroll the viewer to a heading by its slug."
D["toggle_document_scroll_reset"] = "Toggle between the top of the document and the saved reading position."
D["open_document_search"] = "Open the viewer's Find bar."
D["close_document_search"] = "Close the viewer's Find bar."
D["step_document_search_match"] = "Go to the next or previous match of the Find bar."

# ---- demo --------------------------------------------------------------------------------------------
D["show_imgee_demo_content"] = """\
ImGee's showcase -- every feature, in tabs -- drawn in the current window (as ``imgui.show_demo_window`` shows
ImGui's)::

  def draw(windowID, refCon):
      imgee.show_imgee_demo_content()"""
D["show_imgee_demo_window"] = "The showcase in its own ImGui window inside the current one."
D["set_imgee_demo_tab"] = "Select a tab of the next showcase drawn (once: the user can still click tabs)."
D["set_imgee_demo_theme"] = "Apply a theme with the next showcase drawn (once). It sets the window's ImGui style."
D["set_imgee_demo_zoom"] = "Set the showcase's content zoom, from its next frame."
D["toggle_reset_imgee_demo_zoom"] = "Toggle the showcase's zoom between 100% and the last zoom."
D["get_imgee_demo_zoom"] = "The showcase's content zoom."

# ---- widgets: toggles ----------------------------------------------------------------------------------
D["toggle_button"] = """\
An animated on / off switch: a modern replacement for a checkbox::

  changed, self.preview = imgee.toggle_button("Live Preview", self.preview,
                                              item_tooltips=("Preview is **OFF**", "Preview is **ON**"))

.. image:: /images/imgee_widget_toggle_button.gif"""
D["toggle_buttons"] = """\
A joined, two-segment selector, such as ``Metric | Imperial``::

  changed, self.metric = imgee.toggle_buttons("##units", self.metric, "Imperial", "Metric")

.. image:: /images/imgee_widget_toggle_buttons.gif"""
D["toggle_buttons_ex"] = """\
As :func:`toggle_buttons`, and also returns the segment under the mouse: -1 none, 0 Off, 1 On (over the label, or
just after a mouse-wheel step: the selected one). For a hint of your own instead of *item_tooltips*::

  changed, self.metric, hovered = imgee.toggle_buttons_ex("##units", self.metric, "Imperial", "Metric")
  if hovered >= 0:
      imgui.text_disabled(("feet, knots, inHg", "metres, km/h, hPa")[hovered])

C++ has no ``ToggleButtonsEx``: both are ``ImGui::ToggleButtons``, whose *out_hovered_item* only this one returns."""
D["set_default_toggle_button_scale"] = "Scale every toggle switch drawn afterwards (1.0: ImGee's size)."
D["set_default_toggle_button_colors"] = "Colors of every toggle switch drawn afterwards (None: the theme's)."

# ---- widgets: mouse wheel and reset controls -----------------------------------------------------------
D["slider"] = """\
A float slider, also adjusted by the mouse wheel. With *v_default*, a reset button follows it: a click sets
*v_default*, a second click goes back to the value you had (a one-click A/B comparison)::

  changed, self.gamma = imgee.slider("Display Gamma", self.gamma, 1.0, 3.0, 2.2, "%.2f")"""
D["slider_int"] = "As :func:`slider`, for an integer."
D["slider_percent"] = """\
As :func:`slider`, for a fraction displayed as a percentage (0.5 shows ``50%``). *v_min* may be negative and
*v_max* above 1.0: with ``v_max=2.0``, 1.5 shows "150%" with the slider 3/4 of the way."""
D["drag"] = "As :func:`slider`, as a drag box (drag left / right to change it). ``v_min == v_max``: no limits."
D["drag_int"] = "As :func:`drag`, for an integer."
D["combo"] = """\
A combo box whose choice the mouse wheel steps through, closed or open; each choice may have a tooltip. With
*default_item*, a reset button follows it, as for :func:`slider`::

  changed, self.baro = imgee.combo("Baro", self.baro, ["STD", "QNH", "QFE"], 0,
                                   item_tooltips=["29.92 inHg", "Local altimeter", "Field elevation 0"])"""
D["reset_button"] = """\
ImGee's reset button by itself (↺, and ↻ in restore mode), for your own controls. Returns True when clicked: you
reset (or restore) the value."""
D["set_reset_button_undo_enabled"] = "Turn the reset buttons' second-click restore (the A/B toggle) on or off, for every window."
D["get_reset_button_undo_enabled"] = "Whether the reset buttons restore on a second click."
D["set_default_reset_button_label"] = "Text for every reset (and restore) button instead of ImGee's vector arrows."
D["get_default_reset_button_label"] = "The reset buttons' text, None for ImGee's arrow."
D["set_default_restore_button_label"] = "Text for every restore button instead of ImGee's arrow."
D["get_default_restore_button_label"] = "The restore buttons' text, None for ImGee's arrow."
D["set_default_combo_arrow_style"] = "How every wheel combo draws its arrow (:class:`ComboArrowStyle`)."
D["get_default_combo_arrow_style"] = "The combos' arrow style."
D["adjust_item_on_mouse_wheel"] = """\
Give the preceding item mouse-wheel adjustment of a value: any ``imgui`` slider, drag or input, or a plain
button or text showing the value. Call it right after the item. Shift steps 0.25x, Ctrl / Cmd 4x::

  imgui.button(f"COM1 {self.com1:.3f} MHz###com1")
  wheeled, com1 = imgee.adjust_item_on_mouse_wheel(self.com1, 118.0, 136.975, 0.025)
  if wheeled:
      self.com1 = round(com1 / 0.025) * 0.025       # stay on the 25 kHz channels

* **A stable id.** When the item's label shows the value, end it with ``###`` and a fixed id, as above. ImGee keeps
  a wheel gesture with the item that started it; a label that changes (``##`` does not help: the visible text is
  still part of the id) makes a new item each step, and the rest of the gesture is ignored.
* **Exact steps.** The change is *step* times the wheel's movement, which need not be whole notches (a trackpad,
  a free-spinning wheel), and Shift / Ctrl scale it: round the result if the value must stay on a grid. (Rounding
  to the step also makes Shift's quarter steps round away.)"""
D["adjust_item_on_mouse_wheel_int"] = "As :func:`adjust_item_on_mouse_wheel`, for an integer item."
D["cycle_item_on_mouse_wheel"] = """\
Let the mouse wheel step an index while the preceding item is hovered: the index ranges over *v_min* to *v_max*,
or 0 to *item_count* - 1::

  imgui.button(f"{VIEWS[self.view]}###view")      # a stable id: see adjust_item_on_mouse_wheel
  _, self.view = imgee.cycle_item_on_mouse_wheel(self.view, len(VIEWS))"""
D["toggle_item_on_mouse_wheel"] = "Let the mouse wheel turn a bool on (up) or off (down) while the preceding item is hovered."
D["checkbox"] = "``imgui.checkbox``, also switched by the mouse wheel."
D["get_mouse_wheel"] = """\
The vertical mouse-wheel movement this frame, in notches (0 if none). It is not limited to the hovered item: test
``imgui.is_item_hovered()`` yourself. Returns 0 while the current window can scroll vertically (see
:func:`set_mouse_wheel_auto_defeat`). *consume*: clear the movement, so nothing else this frame sees it.

The wheel functions compared:

================================  ==================================  ====================  ==================
Function                          Returns                             0 while the window    *consume* clears
                                                                      scrolls vertically
================================  ==================================  ====================  ==================
``get_mouse_wheel``               vertical movement                   yes                   vertical
(alias ``get_mouse_wheel_v``)
``get_mouse_wheel_h``             horizontal movement                 no                    horizontal
``get_mouse_wheel_either``        vertical if non-zero, else          yes                   both, whichever
(alias ``get_mouse_wheel_any``)   horizontal                                                is returned
================================  ==================================  ====================  =================="""
D["get_mouse_wheel_v"] = "As :func:`get_mouse_wheel`."
D["get_mouse_wheel_h"] = "The horizontal movement, as :func:`get_mouse_wheel` (but never 0 because the window scrolls)."
D["get_mouse_wheel_either"] = """\
The vertical movement if any, else the horizontal one; 0 while the current window can scroll vertically.
*consume* clears both, whichever is returned."""
D["get_mouse_wheel_any"] = "As :func:`get_mouse_wheel_either`."
D["clear_wheel_gesture_lock"] = """\
Release the current wheel gesture. While the wheel keeps turning, the control which took the first notch keeps
it (so a fast spin does not jump to the next control under the mouse); this ends that at once."""
D["set_wheel_gesture_lock_cooldown"] = "How long a pause in the wheel ends a gesture (default 0.45 seconds)."
D["get_wheel_gesture_lock_cooldown"] = "The gesture cooldown, in seconds."
D["set_discrete_wheel_min_interval"] = """\
Minimum time between steps of choice controls (combos, pulldowns, cyclers), so a trackpad's momentum does not run
through every choice."""
D["get_discrete_wheel_min_interval"] = "The configured interval (negative: automatic)."
D["clear_discrete_wheel_ratchet"] = "Forget the last step, so the next notch steps at once."

# ---- widgets: knobs ------------------------------------------------------------------------------------
D["knob"] = """\
A rotary knob: drag up / down, or turn the mouse wheel. Double-click resets it. With *v_default*, a reset button
follows it, as for :func:`slider`::

  changed, self.gain = imgee.knob("Gain", self.gain, 0.0, 2.0, 1.0, "%.1f")"""
D["knob_percent"] = "A knob displaying its value as a percentage."
D["knob_dimmer"] = """\
A dimmer: a knob with a click-stop OFF position below *v_min* (the value then is *v_off*)::

  _, self.panel = imgee.knob_dimmer("Panel", self.panel)"""
D["knob_ex"] = """\
The knob with all its options. Also returns whether it is being dragged, is hovered, and was turned by the wheel
this frame."""

# ---- widgets: spinners ---------------------------------------------------------------------------------
D["spinner"] = "An animated *busy* spinner."
D["activity_spinner"] = "As :func:`spinner`."
D["radial_timer"] = ("A dial filled to *fraction_remaining*, sweeping clockwise or counter-clockwise from 12 o'clock "
                     "(depending on *clockwise* parameter).")
D["progress_dial"] = "As :func:`radial_timer`."
D["countdown_timer"] = "A dial showing *current_sec* of *max_sec* seconds remaining."
D["countdown_dial"] = "As :func:`countdown_timer`."

# ---- widgets: links --------------------------------------------------------------------------------------
D["open_url"] = """\
Open a web page in your browser, or a local document (PDF, text, image, ...) in its viewer. Anything else -- another
kind of address, a program, a folder -- is refused, with a line in XPPython3's log. Returns True if opened."""
D["radio_button"] = "``imgui.radio_button`` with a hand cursor: the first form returns True when clicked; the second sets *v* to *v_button*."
D["selectable"] = "``imgui.selectable`` with a hand cursor."
D["menu_item"] = "``imgui.menu_item`` with a hand cursor, which the mouse wheel can also step through in an open :func:`menu_bar`."
D["attach_item_cursor"] = """\
Show *cursor* while the preceding item is hovered -- for any widget, e.g. a button which looks like a link::

  if imgui.button("Open Checklist"):
      ...
  imgee.attach_item_cursor()"""

# ---- widgets: popups -----------------------------------------------------------------------------------
D["select_pulldown"] = """\
A compact one-line selector. Click it for a list of the choices; closed, it shows the choice and leaves the mouse
wheel to the window; open, the wheel also steps through the choices::

  changed, self.theme = imgee.select_pulldown("##theme", self.theme, themes.THEME_NAMES, themes.THEME_TIPS, 150.0)

The list opens below the selector (*anchor* ``PopupAnchor.above_item``: above it, for a selector at the bottom of a
window). It is not moved to fit the window: leave room for it.

.. image:: /images/imgee_select_pulldown.gif"""
D["select_pulldown_md"] = "As :func:`select_pulldown`, with Markdown tooltips."
D["markdown.select_pulldown"] = "As :func:`select_pulldown_md`."
D["open_popup_at_item"] = """\
Open popup defined by *str_id* (with :func:`anchored_popup`) next to the preceding item.
Returns True if it opened, False if it was open and now closes.
Define and draw the popup with :func:`anchored_popup`."""
D["open_popup_at_pos"] = "As :func:`open_popup_at_item`, next to a screen position. (Recall imgui position is measured from upper left corner.)"
D["begin_anchored_popup"] = "Begin a popup opened with :func:`open_popup_at_item`. When True, draw it and call ``imgui.end_popup()`` (:func:`anchored_popup` does both)."
D["get_last_popup_size"] = "The size of popup *str_id* when it was last drawn."
D["get_last_popup_height"] = "The height of popup *str_id* when it was last drawn."
D["set_default_pulldown_caret"] = "Text for every pulldown's caret instead of ImGee's vector arrow."
D["get_default_pulldown_caret_down"] = "The pulldown caret's text (None: ImGee's arrow)."
D["get_default_pulldown_caret_up"] = "The open pulldown caret's text (None: ImGee's arrow)."
D["draw_pulldown_arrow"] = "Draw ImGee's vector arrow into a draw list."
D["begin_menu_bar"] = """\
Begin a strip of menus (as :func:`menu_bar`). Always returns True; always call :func:`end_menu_bar`."""
D["end_menu_bar"] = "End :func:`begin_menu_bar`."
D["begin_menu"] = "Begin a menu of the strip (as :func:`menu`). When True, draw its items and call :func:`end_menu`."
D["end_menu"] = "End :func:`begin_menu`."
D["is_menu_bar_open"] = "True if a menu of strip *str_id* is open."
D["get_menu_bar_last_popup_size"] = "The size of strip *str_id*'s open menu when it was last drawn."

# ---- widgets: copy buttons ----------------------------------------------------------------------------
D["copy_button"] = "A small button which puts *text_to_copy* on the clipboard and shows *Copied!*. Returns True when clicked."
D["copy_last_item_button"] = """\
A copy button for the preceding ``imgui.input_text``: copies the field's text::

  _, self.code = imgui.input_text("##code", self.code)
  imgui.same_line()
  imgee.copy_last_item_button("##copy_code", self.code)      # (fallback: the field isn't focused)"""

# ---- widgets: file dialogs ----------------------------------------------------------------------------
D["open_file_dialog"] = """\
A file chooser in the current window. Call it every frame with *is_open*, and keep the returned value; it returns
True on the frame a file is picked::

  if imgui.button("Open..."):
      self.open_dialog = True
  if self.open_dialog:
      picked, self.open_dialog, path = imgee.open_file_dialog("Open", True, start_dir, ".py")
      if picked:
          self.load(path)"""
D["save_file_dialog"] = "As :func:`open_file_dialog`, choosing a file name to save to."
D["file_picker_combo"] = "A combo box of the files in *directory*."
DESC = D
CDESC = {}      # (class, field) -> description; (class, None) -> class description
EDESC = {}      # enum -> description

D["document_viewer"] = D["document_viewer"] + """

Returns False once the user closes it (with its close button, when shown) -- ``state.is_open``."""

D["get_mouse_wheel_auto_defeat"] = "Whether ImGee's controls leave the mouse wheel to a scrolling window (see :func:`set_mouse_wheel_auto_defeat`)."
# ---- classes ---------------------------------------------------------------------------------------------
C = CDESC
C[("TooltipConfig", None)] = """\
A tooltip configuration. Start from the one in use, change what you need, and pass it to a tooltip function or
set it as the default::

  cfg = imgee.timed_tooltip.get_current_tooltip_config()     # (a copy)
  cfg.hover_delay_cycles = 10                                # appear sooner
  cfg.bg_color = (0.15, 0.15, 0.18, 1.0)
  imgee.timed_tooltip.set_default_tooltip_config(cfg)

Also available as ``timed_tooltip.Config``. ``copy.copy()`` makes an independent copy.

Timings are in frames (*cycles*); sizes in pixels."""
C[("TooltipConfig", "hover_delay_cycles")] = """\
Frames the mouse must rest on the item before the tooltip appears (default 25). Values from 0 to 5 are treated as
6; a negative value disables hovering altogether, for tooltips shown only by clicking (:func:`text_md_link`)."""
C[("TooltipConfig", "max_display_cycles")] = "Frames before the tooltip closes on its own, before allowing extra time for tall content (default 504); negative: never."
C[("TooltipConfig", "grace_period_cycles")] = "Frames the mouse may be off the item before the tooltip closes (default 12)."
C[("TooltipConfig", "size_skew_multiplier")] = "Extra frames of display per pixel of content height, so long tooltips stay longer (default 0.5, at most 0.875)."
C[("TooltipConfig", "enable_wiggle_latch")] = "Keep the tooltip open while the mouse moves slightly (default True)."
C[("TooltipConfig", "default_wrap_width")] = "Width at which text wraps; short text shrinks to fit (default 360)."
C[("TooltipConfig", "min_wrap_width")] = "Narrowest wrap width (default 240)."
C[("TooltipConfig", "max_wrap_width")] = "Widest wrap width (default 600)."
C[("TooltipConfig", "padding")] = "Space around the content (default (8, 6)). Set it from an ``ImVec2`` or a tuple."
C[("TooltipConfig", "font_scale_policy")] = "How the text follows the window's font scale: see :class:`TooltipFontScalePolicy`."
C[("TooltipConfig", "font_scale_multiplier")] = "Relative text size (default 1.0, not below 0.9)."
C[("TooltipConfig", "font_scale")] = "0 (the default): automatic, by *font_scale_policy*; otherwise an absolute scale, 0.75 to 2.25."
C[("TooltipConfig", "bg_color")] = 'Background color (default: a yellow "sticky note", (1.0, 0.95, 0.6, 1.0)). Set it from an ``ImVec4`` or a tuple.'
C[("TooltipConfig", "text_color")] = "Text color (default: black)."

C[("ZoomableViewportState", None)] = """\
The state of a zoomed region (:func:`begin_zoomed_viewport`): create one, keep it, and pass it every frame. Change
its fields to configure it::

  self.zoom = imgee.ZoomableViewportState()
  self.zoom.default_zoom = 1.25
  self.zoom.enable_ctrl_wheel = True"""
C[("ZoomableViewportState", "zoom")] = "The current zoom: 1.0 is 100%."
C[("ZoomableViewportState", "default_zoom")] = "The zoom :func:`reset_viewport_zoom` returns to (default 1.0)."
C[("ZoomableViewportState", "last_zoom")] = "The previous zoom, for the A/B toggle."
C[("ZoomableViewportState", "min_zoom")] = "Default 0.5."
C[("ZoomableViewportState", "max_zoom")] = "Default 2.5."
C[("ZoomableViewportState", "wheel_step")] = "Zoom change per mouse-wheel notch, with :kbd:`Ctrl` (see *enable_ctrl_wheel*)."
C[("ZoomableViewportState", "button_step")] = "Zoom change per click of the ``-`` and ``+`` buttons (default 0.1)."
C[("ZoomableViewportState", "enable_ctrl_wheel")] = "True: :kbd:`Ctrl` + mouse wheel over the region zooms it."
C[("ZoomableViewportState", "border")] = "True: draw a border around the region."
C[("ZoomableViewportState", "content_padding")] = "Space inside the region (-1: the style's window padding)."

C[("DocumentViewerState", None)] = """\
The state of a document viewer (:func:`document_viewer`): create one per document, keep it, and pass it every
frame. Its fields are also the viewer's current settings, which you may read or change."""
C[("DocumentViewerState", "viewport")] = "The document's zoom: a :class:`ZoomableViewportState`."
C[("DocumentViewerState", "theme_index")] = "The viewer's theme: :class:`DocumentViewerTheme_`."
C[("DocumentViewerState", "transparent_hud")] = "True: a transparent background."
C[("DocumentViewerState", "window_opacity")] = "Opacity of the background, 0.0 to 1.0."
C[("DocumentViewerState", "is_open")] = "False once the user closes the viewer; set True to show it again."
C[("DocumentViewerState", "toc")] = "The document's headings, as of the last frame: a list of :class:`DocumentTocEntry`."

C[("DocumentViewerConfig", None)] = """\
The viewer's options: what it shows, and what happens when its buttons are used. Create one, set what you need,
and pass it with the state::

  cfg = imgee.DocumentViewerConfig()
  cfg.title = "User Manual"
  cfg.show_close_button = True
  cfg.on_close_requested = lambda: self.win.setVisible(False)

The ``show_...`` options show (True) or hide (False) parts of the viewer. The ``on_...`` options are Python
callables, called when the user uses the matching control; errors in them are logged."""
C[("DocumentViewerConfig", "title")] = "Title in the header; *medium_title* and *compact_title* are used when the window is narrow."
C[("DocumentViewerConfig", "enable_search_shortcut")] = "True: :kbd:`Ctrl+F` (:kbd:`Cmd+F`) opens the search bar while the viewer is focused. Off by default, so the key reaches X-Plane."
C[("DocumentViewerConfig", "enable_image_lightbox")] = "True: clicking an image enlarges it."
C[("DocumentViewerConfig", "show_image_captions")] = "True: images show their *alt* text as a caption."
C[("DocumentViewerConfig", "toc_width")] = "Width of the sections pulldown."
C[("DocumentViewerConfig", "max_toc_heading_level")] = "Deepest heading level listed in the sections pulldown."
C[("DocumentViewerConfig", "on_close_requested")] = "Called (no arguments) when a close button is clicked."
C[("DocumentViewerConfig", "on_reload_requested")] = "Called when the reload button is clicked."
C[("DocumentViewerConfig", "on_zoom_changed")] = "Called with ``(old_zoom, new_zoom)``."
C[("DocumentViewerConfig", "on_theme_changed")] = "Called with the new theme index."

C[("DocumentTocEntry", None)] = "One heading of a document (:attr:`DocumentViewerState.toc`, :func:`parse_markdown_toc`)."
C[("MenuBarConfig", None)] = "Layout of a menu strip (:func:`begin_menu_bar`)."
C[("MenuBarState", None)] = "The state of a menu strip; optional (:func:`begin_menu_bar` keeps one per id otherwise)."
C[("MarkdownConfig", None)] = """\
Markdown rendering options, for the functions taking *config_override*. Without one, a window's Markdown uses its
own default configuration, whose fonts come from the window's font roles (see :func:`set_font_role`). Note that a
new ``MarkdownConfig()`` has no fonts: bold, italic and headings then use the body font."""

E = EDESC
E["BadgeVariant"] = "Color schemes for :func:`badge`, :func:`pill`, :func:`tag` and :func:`kbd`."
E["ImFontRole"] = "Font roles: see :func:`set_font_role`."
E["ComboArrowStyle"] = "How wheel combos draw their arrow (:func:`set_default_combo_arrow_style`)."
E["PopupAnchor"] = "Where an anchored popup opens, relative to its item."
E["PopupAlign"] = "How an anchored popup is aligned with its item."
E["DocumentViewerTheme_"] = "The document viewer's themes."
E["KnobFlags_"] = "Flags for the knobs (combine with ``|``)."
E["TooltipFontScalePolicy"] = """\
Values for :attr:`TooltipConfig.font_scale_policy`: *damped* (the default) grows the text with the window's font
scale, but less and less as it gets larger; *fixed_chrome* keeps it at normal size; *linear_inherit* scales it
exactly with the window's font scale."""
