// _imgui.imgee: the bindings written by hand -- what a mechanical binding would get wrong
// (gen/policy.py, HAND, says why for each), and XPPython3's additions:
//
//   imgee.register_memory_image / unregister_memory_image / has_memory_image / image
//       Markdown ![alt](name) and icon=name on badges and pills draw images registered
//       here. (document_viewer() also loads images from files and the web: see document images.)
//   imgee.live_contexts()      diagnostic: ImGui contexts ImGee keeps state for
//   imgee.load_fonts(size)     ImGee's Roboto fonts as the window's font roles (also automatic: runtime.cpp)
//
// Images: xp_imgui's renderers service ImGui's managed textures, giving each its id when it uploads it
// (the next frame). Each window (ImGui context) gets its own copy of a registered image, as each has
// its own renderer; until the upload, the image is skipped rather than drawn white.
#include "nb_common.h"
#include "generated_icon_names.h"   // kImGeeVectorIconNames (gen_imgee.py, from ImGui::IsVectorIcon)

#include <memory>
#include <type_traits>

namespace TT = ImGui::TimedTooltip;

// ---- registered images ----------------------------------------------------------------------------

struct Pixels { int w = 0, h = 0; std::vector<unsigned char> rgba; };
static std::map<std::string, std::shared_ptr<Pixels>> g_images;                       // name -> pixels
static std::map<ImGuiContext*, std::map<std::string, ImTextureData*>> g_textures;     // per window

static ImTextureData* texture_for(const std::string& name) {
    auto img = g_images.find(name);
    if (img == g_images.end()) return nullptr;
    auto& per = g_textures[ImGui::GetCurrentContext()];
    auto it = per.find(name);
    if (it != per.end()) return it->second;
    ImTextureData* t = IM_NEW(ImTextureData)();
    t->Create(ImTextureFormat_RGBA32, img->second->w, img->second->h);
    memcpy(t->Pixels, img->second->rgba.data(), img->second->rgba.size());
    ImGui::RegisterUserTexture(t);                       // the renderer uploads every managed texture
    per[name] = t;
    return t;
}

void pgee::forget_context_images(ImGuiContext* ctx) {
    auto it = g_textures.find(ctx);
    if (it == g_textures.end()) return;
    ImGuiContext* prev = ImGui::GetCurrentContext();
    ImGui::SetCurrentContext(ctx);                       // (the renderer has already released the GPU side)
    for (auto& kv : it->second) {
        ImGui::UnregisterUserTexture(kv.second);
        kv.second->DestroyPixels();
        IM_DELETE(kv.second);
    }
    ImGui::SetCurrentContext(prev);
    g_textures.erase(it);
}

// ImGee's named-texture hook (badge/pill icon=): asked at draw time, every frame. (Not by <icon>, icon() or
// icon_button(): they draw only vector icons.)
static ImTextureID resolve_named(const char* name, ImVec2* out_size) {
    ImTextureData* t = name ? texture_for(name) : nullptr;
    if (!t) return (ImTextureID)0;
    if (out_size) *out_size = ImVec2((float)t->Width, (float)t->Height);
    return t->GetTexID();                                // 0 until uploaded: ImGee then draws nothing
}

// ---- badge / pill / kbd (user decision 2026-12-23) -------------------------------------------------------------
// One function each over ImGee's Badge / Pill / BadgeNamed / PillNamed / Kbd overloads. Badge and
// Pill end in the core Badge(text, bg, fg*, rounding, texture, icon_size, icon_name); Kbd in
// Kbd(label, bg*, fg*).
//   colors: a BadgeVariant, a background Color (text: black or white, by ImGee), or a (background, text) pair;
//           for kbd also None (the theme's key cap colors), and None inside the pair (that one from the theme)
//   icon:   an int texture id; or a str: a registered memory image (as BadgeNamed: its own size when icon_size
//           is None), else one of ImGee's vector icons; any other name is a ValueError
static ImVec4 capsule_color(PyObject* o) {               // pgee::color, its TypeError raised through nanobind
    try {
        return pgee::color(o);
    } catch (const pgee::PyError&) {
        throw nb::python_error();
    }
}

struct CapsuleColors {
    bool is_variant = false;
    ImGui::ImGuiBadgeVariant variant = ImGui::ImGuiBadgeVariant_Default;
    bool has_bg = false, has_fg = false;
    ImVec4 bg, fg;
};

static CapsuleColors capsule_colors(const char* fn, nb::handle colors, bool allow_none) {
    CapsuleColors c;
    PyObject* o = colors.ptr();
    if (nb::isinstance<ImGui::ImGuiBadgeVariant>(colors)) {
        c.is_variant = true;
        c.variant = nb::cast<ImGui::ImGuiBadgeVariant>(colors);
    } else if (allow_none && colors.is_none()) {
    } else if (PySequence_Check(o) && !PyUnicode_Check(o) && PySequence_Size(o) == 2) {
        nb::object b = nb::steal(PySequence_GetItem(o, 0)), f = nb::steal(PySequence_GetItem(o, 1));
        if (!b || !f) throw nb::python_error();
        if (!(allow_none && b.is_none())) { c.bg = capsule_color(b.ptr()); c.has_bg = true; }
        if (!(allow_none && f.is_none())) { c.fg = capsule_color(f.ptr()); c.has_fg = true; }
    } else if (PySequence_Check(o) || PyLong_Check(o) || PyObject_HasAttrString(o, "w")) {
        c.bg = capsule_color(o);
        c.has_bg = true;
    } else {
        throw nb::type_error((std::string("imgee.") + fn + ": colors must be a BadgeVariant, a Color, or a "
                              "(background, text) pair of Colors" + (allow_none ? ", or None" : "")).c_str());
    }
    return c;
}

static void capsule(const char* fn, const std::optional<std::string>& text, nb::handle colors, nb::handle icon,
                    std::optional<ImVec2> icon_size, float rounding) {
    pgee::enter_nb();                                    // (first: the image lookup uses the window's context)
    CapsuleColors c = capsule_colors(fn, colors, false);
    if (c.is_variant) {
        ImGui::Detail::GetBadgeColors(c.variant, c.bg, c.fg);
        c.has_fg = true;
    }

    ImTextureID tex = (ImTextureID)0;
    ImVec2 size = icon_size ? *icon_size : ImVec2(0.0f, 0.0f);
    std::string vector_name;
    if (icon.is_none()) {
    } else if (PyLong_Check(icon.ptr()) && !PyBool_Check(icon.ptr())) {
        tex = (ImTextureID)PyLong_AsUnsignedLongLongMask(icon.ptr());
        if (PyErr_Occurred()) throw nb::python_error();
    } else if (PyUnicode_Check(icon.ptr())) {
        std::string name = nb::cast<std::string>(icon);
        if (g_images.count(name)) {                      // a registered image wins over a vector icon of that name
            ImVec2 native(0.0f, 0.0f);
            tex = resolve_named(name.c_str(), &native);  // 0 until the renderer uploads it: no icon that frame
            if (size.x <= 0.0f && size.y <= 0.0f) size = native;
        } else if (ImGui::IsVectorIcon(name.c_str())) {
            vector_name = name;
        } else {
            throw nb::value_error((std::string("imgee.") + fn + ": unknown icon '" + name + "': neither a registered "
                                   "image (register_memory_image) nor one of ImGee's vector icons (is_vector_icon)").c_str());
        }
    } else {
        throw nb::type_error((std::string("imgee.") + fn + ": icon must be a str (an icon or image name), "
                              "an int (a texture id), or None").c_str());
    }

    const char* t = (text && !text->empty()) ? text->c_str() : nullptr;
    static_cast<void (*)(const char*, const ImVec4&, const ImVec4*, float, ImTextureID, ImVec2, const char*)>(
        &ImGui::Badge)(t, c.bg, c.has_fg ? &c.fg : nullptr, rounding, tex, size,
                       vector_name.empty() ? nullptr : vector_name.c_str());
}

static void kbd(const std::string& label, nb::handle colors) {
    pgee::enter_nb();
    CapsuleColors c = capsule_colors("kbd", colors, true);
    if (c.is_variant) {                                  // (ImGee: the Default variant is the theme's colors)
        static_cast<void (*)(const char*, ImGui::ImGuiBadgeVariant)>(&ImGui::Kbd)(label.c_str(), c.variant);
        return;
    }
    static_cast<void (*)(const char*, const ImVec4*, const ImVec4*)>(&ImGui::Kbd)(
        label.c_str(), c.has_bg ? &c.bg : nullptr, c.has_fg ? &c.fg : nullptr);
}

// The value of a name="..." / name=... attribute in an <img> attribute string, or "".
static std::string name_attribute(const std::string& s) {
    for (size_t p = s.find("name="); p != std::string::npos; p = s.find("name=", p + 5)) {
        if (p > 0 && s[p - 1] != ' ' && s[p - 1] != '\t') continue;      // (not e.g. "filename=")
        size_t v = p + 5;
        if (v < s.size() && (s[v] == '"' || s[v] == '\'')) {
            size_t e = s.find(s[v], v + 1);
            return s.substr(v + 1, (e == std::string::npos ? s.size() : e) - v - 1);
        }
        size_t e = s.find_first_of(" \t/", v);
        return s.substr(v, (e == std::string::npos ? s.size() : e) - v);
    }
    return std::string();
}

// Markdown images: registered memory images only (no disk or network access). The link is whatever the
// Markdown gave: a plain name (![alt](name)), "<name =48 left>", "name{width=220 float=right}", or, for an
// <img ...> tag, the tag's whole attribute string (src="name" width="32" float="left" lightbox /). As
// ImGee's own callback (MarkdownImageService::DefaultMarkdownImageCallback) does, parse it with ImGee's
// modifier parser and apply the modifiers -- size, float, caption, lightbox -- to the result; only the
// texture lookup differs. `name=` is accepted as a synonym of `src=` (LuiGee's <img name=... />).
static ImGui::MarkdownImageData image_callback(ImGui::MarkdownLinkCallbackData data) {
    namespace MIS = ImGui::MarkdownImageService;
    ImGui::MarkdownImageData img;
    std::string raw(data.link ? data.link : "", data.link ? (size_t)data.linkLength : 0);
    MIS::MarkdownImageModifiers mods = MIS::ParseMarkdownImageModifiers(raw);
    std::string name = mods.clean_url;
    if (name.empty()) name = name_attribute(raw);
    if (name.rfind("texture://", 0) == 0) name = name.substr(10);
    ImTextureData* t = texture_for(name);
    if (!t) t = texture_for(raw.substr(0, raw.find('|')));          // "name|modifiers": the name part
    if (t && t->GetTexID() != (ImTextureID)0) {
        ImVec2 native((float)t->Width, (float)t->Height);
        img.isValid = true;
        img.useLinkCallback = false;
        img.user_texture_id = t->GetTexID();
        img.size = img.native_size = native;
        MIS::ApplyMarkdownImageModifiers(img, mods, native, false);
    } else if (t) {
        img.isLoading = true;                            // registered: uploaded by the renderer at the end of this frame
    }
    return img;
}

// ---- document images ------------------------------------------------------------------------------
// document_viewer() also draws images from files and the web. ImGee's own service finds, downloads (in a
// thread), decodes and caches them, then asks the host for a texture id, once, for all windows. Here the pixels
// become a registered image under a private name, and the id a stand-in for it; pgee_DocumentImageCallback then
// replaces the stand-in with the id of the current window's own texture.
static const int DOC_IMAGE_IDS = 0x40000000;             // stand-ins: above any real texture id

static std::string doc_image_name(ImTextureID id) { return "\n" + std::to_string((int)id); }

static ImTextureID create_doc_image(const unsigned char* rgba, int width, int height, void*) {
    static int count = 0;
    auto p = std::make_shared<Pixels>();
    p->w = width;
    p->h = height;
    p->rgba.assign(rgba, rgba + (size_t)width * (size_t)height * 4);
    ImTextureID id = (ImTextureID)(DOC_IMAGE_IDS + ++count);
    g_images[doc_image_name(id)] = p;
    return id;
}

static void delete_doc_image(ImTextureID id, void*) { g_images.erase(doc_image_name(id)); }

ImGui::MarkdownImageData ImGui::MarkdownImageService::pgee_DocumentImageCallback(MarkdownLinkCallbackData data) {
    MarkdownImageData img = image_callback(data);        // a registered image first
    if (img.isValid || img.isLoading) return img;
    img = DefaultMarkdownImageCallback(data);
    if (!img.isValid || (int)img.user_texture_id <= DOC_IMAGE_IDS) return img;
    ImTextureData* t = texture_for(doc_image_name(img.user_texture_id));
    if (t && t->GetTexID() != (ImTextureID)0) {
        img.user_texture_id = t->GetTexID();
    } else {                                             // uploaded by the renderer at the end of this frame
        img.isValid = false;
        img.isLoading = t != nullptr;
    }
    return img;
}

// A download still running when the process exits must not touch ImGee's queue, destroyed by then: downloads of
// an older cache generation are dropped. (Made after the queue, so destroyed before it.)
struct StopDownloadsAtExit {
    StopDownloadsAtExit() {
        ImGui::MarkdownImageService::GetCompletedMutex();
        ImGui::MarkdownImageService::GetCompletedQueue();
    }
    ~StopDownloadsAtExit() { ImGui::MarkdownImageService::GetCacheGeneration().fetch_add(1); }
};

// ---- stationary tooltips with a str id ------------------------------------------------------------------
// A str id must hash to the same ImGuiID at begin and at end. ImGee's own str overloads call GetID()
// in both, but begin switches to the tooltip's window, so end hashed a different id, found no state,
// skipped its PopFont() and ImGui asserted ("Missing PopFont()"). Here the id resolved at begin (in
// the item's window) is remembered for the matching end.
static std::map<std::pair<ImGuiContext*, std::string>, ImGuiID> g_open_str_ids;

void pgee::forget_context_tooltips(ImGuiContext* ctx) {
    for (auto it = g_open_str_ids.begin(); it != g_open_str_ids.end();)
        it = (it->first.first == ctx) ? g_open_str_ids.erase(it) : std::next(it);
}

static void remember_open(nb::handle str_id, ImGuiID hid, bool open) {
    if (open && nb::isinstance<nb::str>(str_id))
        g_open_str_ids[{ImGui::GetCurrentContext(), nb::cast<std::string>(str_id)}] = hid;
}

// A MarkdownConfig argument (None: nullptr). Its Python class holds a subclass declared in generated_imgee.cpp (which
// owns the strings), whose only base, at the same address, is ImGee's struct.
static const ImGui::MarkdownConfig* markdown_config(nb::handle config, nb::handle type) {
    if (config.is_none()) return nullptr;
    if (!nb::isinstance(config, type))
        throw nb::type_error("config must be a MarkdownConfig or None");
    return nb::inst_ptr<ImGui::MarkdownConfig>(config);
}

// markdown.text()'s wrap and config, as what to give ImGee.
struct MarkdownWrap {
    ImGui::MarkdownConfig no_wrap;
    const ImGui::MarkdownConfig* config;
    bool at_window_edge = false;                            // else ImGee's Text: at the config's width, or at the wrap
    MarkdownWrap(bool wrap, const ImGui::MarkdownConfig* c) : config(c) {       // position in effect
        if (wrap) {
            at_window_edge = ImGui::GetCurrentWindow()->DC.TextWrapPos < 0.0f;
        } else {
            if (!c) c = ImGui::GetDefaultMarkdownConfig();
            if (c) no_wrap = *c;
            no_wrap.wrapWidth = -1.0f;
            config = &no_wrap;
        }
    }
};

// The tooltip set with set_default_tooltip_config(): ImGee keeps the pointer, so the binding owns it.
static std::unique_ptr<TT::TooltipConfig> g_default_tooltip_config;

// Host hooks: Python callables behind ImGee's plain C pointers without userData (bool(*)() / float(*)()), queried
// by ImGee while a window draws -- the host (XPPython3) answers for the window being drawn: VR laser wand, window
// being moved. Process-wide; leaked on purpose (never destroyed after Python finalizes). A callable that raises
// is reported, and the hook answers false / 0.0.
struct HostHook {
    nb::object* fn = nullptr;
    const char* where;
    explicit HostHook(const char* w) : where(w) {}
    template <class R> R call() {
        if (!fn || !fn->is_valid() || !Py_IsInitialized()) return R(0);
        nb::gil_scoped_acquire gil;
        try {
            nb::object r = (*fn)();
            if constexpr (std::is_same_v<R, bool>) return PyObject_IsTrue(r.ptr()) == 1;
            else return nb::cast<R>(r);
        } catch (nb::python_error& e) {
            e.restore();
            pgee::report_callback_error(where);
        } catch (const std::exception& e) {
            pgee::log((std::string("[imgee ") + where + "] " + e.what()).c_str());
        }
        PyErr_Clear();
        return R(0);
    }
    void set(std::optional<nb::callable> f) {        // the caller then sets ImGee's pointer (or nullptr)
        if (!fn) fn = new nb::object();
        *fn = f ? nb::object(*f) : nb::object();
    }
    nb::object get(bool registered) const { return (registered && fn && fn->is_valid()) ? *fn : nb::none(); }
};
static HostHook g_hoverless("host hoverless pointer callback");
static HostHook g_moving("host window moving callback");
static HostHook g_wheel_interval("discrete wheel min interval callback");
static bool hoverless_trampoline() { return g_hoverless.call<bool>(); }
static bool moving_trampoline() { return g_moving.call<bool>(); }
static float wheel_interval_trampoline() { return g_wheel_interval.call<float>(); }

// ImGee's proxy-tooltip cores take the click and the toggle for both kinds of text; only va_list forms do.
static bool tooltip_proxy(bool markdown, ImGuiID id, bool is_hovered, const ImGui::TimedTooltip::TooltipConfig* config,
                          bool is_clicked, bool toggle_on_click, const char* fmt, ...) {
    va_list args;
    va_start(args, fmt);
    bool r = markdown ? ImGui::TimedTooltip::TextMDProxyV(id, is_hovered, config, fmt, args, is_clicked, toggle_on_click)
                      : ImGui::TimedTooltip::TextProxyV(id, is_hovered, config, fmt, args, is_clicked, toggle_on_click);
    va_end(args);
    return r;
}

void pgee_bind_hand(nb::module_& m) {
    ImGui::SetNamedTextureResolver(&resolve_named);
    ImGui::SetDefaultMarkdownImageCallback(&image_callback);    // replaces ImGee's disk/network image service
    ImGee::HostBackend backend;
    backend.CreateTextureRGBA8 = &create_doc_image;             // ... which document_viewer() uses
    backend.DeleteTexture = &delete_doc_image;
    ImGee::SetHostBackend(backend);
    static StopDownloadsAtExit stop_downloads_at_exit;

    m.def("register_memory_image", [](const std::string& name, nb::bytes data) {
        int w = 0, h = 0;
        unsigned char* px = ImGeeStbi::LoadFromMemory(data.c_str(), data.size(), &w, &h);
        if (!px) return nb::make_tuple(false, 0, 0);
        auto p = std::make_shared<Pixels>();
        p->w = w;
        p->h = h;
        p->rgba.assign(px, px + (size_t)w * h * 4);
        ImGeeStbi::ImageFree(px);
        g_images[name] = p;
        return nb::make_tuple(true, w, h);
    }, nb::arg("name"), nb::arg("data"),
       "register_memory_image(name, data) -> (ok, width, height): PNG/JPEG/BMP/GIF/TGA bytes, usable as\n"
       "![alt](name) in Markdown, icon=name on badges and pills, and with image(name).");
    m.def("unregister_memory_image", [](const std::string& name) { g_images.erase(name); }, nb::arg("name"));
    m.def("has_memory_image", [](const std::string& name) { return g_images.count(name) > 0; }, nb::arg("name"));
    m.def("memory_image_names", []() {
        std::vector<std::string> names;
        for (const auto& kv : g_images) names.push_back(kv.first);         // (a std::map: sorted)
        return names;
    }, "memory_image_names() -> list[str]: the names registered with register_memory_image, sorted.");
    // ImGee keeps no list of its vector icons: gen_imgee.py reads one from ImGui::IsVectorIcon (user 2026-12-23).
    m.def("vector_icon_names", []() {
        return std::vector<std::string>(std::begin(kImGeeVectorIconNames), std::end(kImGeeVectorIconNames));
    }, "vector_icon_names() -> list[str]: ImGee's vector icon names (canonical spellings; is_vector_icon()\n"
       "also accepts aliases such as 'cog', 'fa-gear' or '⚙').");
    m.def("image", [](const std::string& name, std::optional<ImVec2> size) {
        pgee::enter_nb();
        ImTextureData* t = texture_for(name);
        if (!t) return false;
        ImGui::Image(t->GetTexRef(), size ? *size : ImVec2((float)t->Width, (float)t->Height));
        return true;
    }, nb::arg("name"), nb::arg("size").none() = nb::none(),
       "image(name, size=None) -> bool: imgui.image() of a registered memory image (False if not registered).");
    // Assigning fonts yourself: imgee then never loads its own for this window (runtime.cpp, auto_fonts).
    m.def("set_font_role", [](ImGui::ImFontRole role, ImFont* font) {
        pgee::enter_nb(false);
        ImGui::SetFontRole(role, font);
    }, nb::arg("role"), nb::arg("font"),
       "ImGui::SetFontRole (extensions/Typography/imgui_font_roles.h)");
    m.def("clear_font_roles", []() {
        pgee::enter_nb(false);
        ImGui::ClearFontRoles();
    }, "ImGui::ClearFontRoles (extensions/Typography/imgui_font_roles.h)");
    m.def("load_fonts", [](std::optional<float> size) {
        pgee::enter_nb();
        return pgee::load_fonts(size ? *size : 0.0f);
    }, nb::arg("size").none() = nb::none(),
       "load_fonts(size=None) -> bool: ImGee's Roboto fonts -- bold, italic, bold-italic, monospace -- loaded into\n"
       "the current window's font atlas and set as its font roles, at `size` pixels (None: the current font size).\n"
       "False if a font file is missing.");
    m.def("_set_font_dir", [](const std::string& dir) { pgee::set_font_dir(dir); }, nb::arg("dir"));
    m.def("live_contexts", []() { return pgee::live_context_count(); },
          "Diagnostic: the number of ImGui contexts imgee currently keeps state for.");

    m.def("button", [](const std::string& label, std::optional<ImVec2> size) {
        pgee::enter_nb();
        return ImGui::ButtonLink(label.c_str(), size ? *size : ImVec2(0.0f, 0.0f));
    }, nb::arg("label"), nb::arg("size").none() = nb::none(),
       "button(label, size=None) -> LinkClickResult: imgui.button with a hand cursor (ImGui::ButtonLink).");
    m.def("small_button", [](const std::string& label) {
        pgee::enter_nb();
        return ImGui::SmallButtonLink(label.c_str());
    }, nb::arg("label"),
       "small_button(label) -> LinkClickResult: imgui.small_button with a hand cursor (ImGui::SmallButtonLink).");

    // File dialogs, called every frame with the caller's is_open: -> (is_open, filepath). False: nothing drawn
    // (ImGee resets the dialog). C++'s result is dropped: filepath is written only when a file is picked, which
    // also closes the dialog -- else it is None (not open, still open, or canceled).
    m.def("open_file_dialog", [](const std::string& title, nb::handle is_open_arg, const std::string& starting_dir,
                                 nb::handle extensions_arg, const std::string& confirm_label,
                                 bool restrict_to_starting_dir) {
        std::optional<std::string> extensions = pgee::str_or_seq(extensions_arg, ";");
        pgee::enter_nb();
        bool is_open = static_cast<bool>(nb::bool_(is_open_arg));
        std::string path;
        ImGui::OpenFileDialog(title.c_str(), &is_open, &path, starting_dir.c_str(),
                              extensions ? extensions->c_str() : nullptr, confirm_label.c_str(),
                              restrict_to_starting_dir);
        return nb::make_tuple(is_open, path.empty() ? nb::object(nb::none()) : nb::object(nb::str(path.c_str())));
    }, nb::arg("title"), nb::arg("is_open"), nb::arg("starting_dir") = ".", nb::arg("extensions").none() = nb::none(),
       nb::arg("confirm_label") = "Open", nb::arg("restrict_to_starting_dir") = false,
       "open_file_dialog(title, is_open, starting_dir='.', extensions=None, confirm_label='Open',\n"
       "restrict_to_starting_dir=False) -> (is_open, filepath):\n"
       "call every frame with your flag; (True, None) while open, (False, path) when a file is picked, else (False, None).");
    m.def("save_file_dialog", [](const std::string& title, nb::handle is_open_arg, const std::string& starting_dir,
                                 const std::string& default_filename, nb::handle extensions_arg,
                                 const std::string& confirm_label, bool restrict_to_starting_dir) {
        std::optional<std::string> extensions = pgee::str_or_seq(extensions_arg, ";");
        pgee::enter_nb();
        bool is_open = static_cast<bool>(nb::bool_(is_open_arg));
        std::string path;
        ImGui::SaveFileDialog(title.c_str(), &is_open, &path, starting_dir.c_str(), default_filename.c_str(),
                              extensions ? extensions->c_str() : nullptr, confirm_label.c_str(),
                              restrict_to_starting_dir);
        return nb::make_tuple(is_open, path.empty() ? nb::object(nb::none()) : nb::object(nb::str(path.c_str())));
    }, nb::arg("title"), nb::arg("is_open"), nb::arg("starting_dir") = ".", nb::arg("default_filename") = "",
       nb::arg("extensions").none() = nb::none(), nb::arg("confirm_label") = "Save",
       nb::arg("restrict_to_starting_dir") = false,
       "save_file_dialog(title, is_open, starting_dir='.', default_filename='', extensions=None, confirm_label='Save',\n"
       "restrict_to_starting_dir=False) ->\n"
       "(is_open, filepath): as open_file_dialog.");

    // One text link for Python: Dear ImGui's TextLink (ImGee's TextLink is TextUnformatted with a hand
    // cursor; ExternalTextLink adds an icon). The url opens through pgee::open_url, like every link.
    m.def("set_discrete_wheel_min_interval_callback", [](std::optional<nb::callable> fn) {
        ImGui::SetDiscreteWheelMinIntervalCallback(nullptr);
        g_wheel_interval.set(fn);
        if (fn) ImGui::SetDiscreteWheelMinIntervalCallback(&wheel_interval_trampoline);
    }, nb::arg("fn").none(),
       "set_discrete_wheel_min_interval_callback(fn) -> None: fn() -> float, the minimum seconds between steps of\n"
       "choice controls for the window being drawn, used while set_discrete_wheel_min_interval() is automatic (< 0).\n"
       "None unregisters it.");
    m.def("get_discrete_wheel_min_interval_callback", []() {
        return g_wheel_interval.get(ImGui::GetDiscreteWheelMinIntervalCallback() == &wheel_interval_trampoline);
    }, "get_discrete_wheel_min_interval_callback() -> Callable[[], float] | None: the callable registered, or None.");

    // The default popup anchor gap: ImGee's FLT_MAX ("flush") is None, as anchor_gap_y elsewhere. No context needed.
    m.def("get_default_popup_anchor_gap", []() -> std::optional<float> {
        float g = ImGui::GetDefaultPopupAnchorGap();
        return g == FLT_MAX ? std::nullopt : std::optional<float>(g);
    }, "get_default_popup_anchor_gap() -> float | None: the vertical gap in pixels between an item and its anchored\n"
       "popup, used when none is given; None: flush.");
    m.def("set_default_popup_anchor_gap", [](std::optional<float> gap_y) {
        ImGui::SetDefaultPopupAnchorGap(gap_y ? *gap_y : FLT_MAX);
    }, nb::arg("gap_y").none(),
       "set_default_popup_anchor_gap(gap_y) -> None: the default vertical gap in pixels between an item and its\n"
       "anchored popup (None: flush).");

    m.def("text_link", [](const std::string& label, std::optional<std::string> url,
                          std::optional<pgee::Color> color, bool external) {
        pgee::enter_nb();
        if (color) ImGui::PushStyleColor(ImGuiCol_TextLink, color->v);
        bool clicked = external ? ImGui::ExternalTextLink(label.c_str(), nullptr) : ImGui::NativeTextLink(label.c_str());
        if (color) ImGui::PopStyleColor();
        if (clicked && url && !url->empty()) pgee::open_url(*url);
        return clicked;
    }, nb::arg("label"), nb::arg("url").none() = nb::none(), nb::arg("color").none() = nb::none(),
       nb::arg("external") = false,
       "text_link(label, url=None, color=None, external=False) -> bool: a text link; True when clicked, then\n"
       "opens url (as open_url) if given. color=None: the theme's link color. external=True: an external-link icon.");

    // One icon button (user decision 2026-12-23): label is a Dear ImGui label. With no visible text ("##id", or "")
    // it is ImGee's IconButton (icon-only, square, the icon grows with size); otherwise ButtonIcon (icon + text).
    m.def("icon_button", [](const std::string& label, const std::string& icon_name, std::optional<ImVec2> size,
                            bool icon_on_right, std::optional<std::string> tooltip, std::optional<pgee::Color> icon_color) {
        pgee::enter_nb();
        const ImVec2 sz = size ? *size : ImVec2(0.0f, 0.0f);
        const char* tip = tooltip ? tooltip->c_str() : nullptr;
        const ImVec4* col = icon_color ? &icon_color->v : nullptr;
        if (label.find("##") == 0 || label.empty())
            return ImGui::IconButton(label.empty() ? "##icon_button" : label.c_str(), icon_name.c_str(), sz, tip, col);
        return ImGui::ButtonIcon(label.c_str(), icon_name.c_str(), sz, icon_on_right, tip, col);
    }, nb::arg("label"), nb::arg("icon_name"), nb::arg("size").none() = nb::none(), nb::arg("icon_on_right") = false,
       nb::arg("tooltip").none() = nb::none(), nb::arg("icon_color").none() = nb::none(),
       "icon_button(label, icon_name, size=None, icon_on_right=False, tooltip=None, icon_color=None) -> bool: a button\n"
       "with a vector icon; label '##id' (no visible text): icon only; otherwise the icon and the text.");

    // badge / pill: see capsule() above. Pills are badges with full rounding (ImGee's Pill: 999).
    const nb::object default_colors = nb::cast(ImGui::ImGuiBadgeVariant_Default);
    m.def("badge", [](std::optional<std::string> text, nb::handle colors, nb::handle icon,
                      std::optional<ImVec2> icon_size, std::optional<float> rounding) {
        capsule("badge", text, colors, icon, icon_size, rounding ? *rounding : -1.0f);
    }, nb::arg("text").none() = nb::none(), nb::arg("colors") = default_colors, nb::arg("icon").none() = nb::none(),
       nb::arg("icon_size").none() = nb::none(), nb::arg("rounding").none() = nb::none(),
       "badge(text=None, colors=BadgeVariant.default, icon=None, icon_size=None, rounding=None): a small label.\n"
       "colors: a BadgeVariant, a background Color, or (background, text) Colors. icon: a vector icon or registered\n"
       "image name, or a texture id. rounding=None: the theme's.");
    m.def("pill", [](std::optional<std::string> text, nb::handle colors, nb::handle icon,
                     std::optional<ImVec2> icon_size) {
        capsule("pill", text, colors, icon, icon_size, 999.0f);
    }, nb::arg("text").none() = nb::none(), nb::arg("colors") = default_colors, nb::arg("icon").none() = nb::none(),
       nb::arg("icon_size").none() = nb::none(),
       "pill(text=None, colors=BadgeVariant.default, icon=None, icon_size=None): a fully rounded badge.");
    m.def("kbd", [](const std::string& key_label, nb::handle colors) { kbd(key_label, colors); },
          nb::arg("key_label"), nb::arg("colors").none() = nb::none(),
          "kbd(key_label, colors=None): a keyboard key cap. colors: None (the theme's key cap colors), a\n"
          "BadgeVariant, a background Color, or (background, text) Colors, either of which may be None.");

    m.def("end_zoomed_viewport", [](ImGui::ZoomableViewportState* state) {
        pgee::enter_nb();
        if (state) ImGui::EndZoomedViewport(*state);
        else ImGui::EndZoomedViewport();
    }, nb::arg("state").none() = nb::none(),
       "ImGui::EndZoomedViewport (extensions/Viewport/imgui_zoomable_viewport.h): state=None calls the no-argument form.");

    nb::module_ tt = nb::borrow<nb::module_>(m.attr("timed_tooltip"));
    // ImGee's begin has no click handling: the click goes to HandleTooltipClick first, as TextProxyV does before
    // the same core. begin_stationary_tooltip: None follows the previous item (its own click-toggle mark, keyed by
    // its id; imgui.is_item_clicked()). The proxy, as text_proxy: the caller's bools, nothing from the previous item.
    auto stationary_click = [](ImGuiID hid, bool toggle_on_click, bool is_clicked, TT::TooltipConfig* config) {
        TT::Detail::ApplyPendingInteractedRect(hid, config);
        TT::HandleTooltipClick(hid, is_clicked, toggle_on_click, config);
    };
    tt.def("begin_stationary_tooltip", [stationary_click](nb::handle str_id, std::optional<bool> toggle_on_click,
                                                          std::optional<bool> is_clicked, TT::TooltipConfig* config) {
        pgee::enter_nb();
        ImGuiID hid = pgee::nb_id(str_id);
        bool toggle = toggle_on_click ? *toggle_on_click
                                      : ImGui::Detail::ShouldToggleTooltipOnClick(ImGui::GetItemID(), ImGui::IsItemActive());
        stationary_click(hid, toggle, is_clicked ? *is_clicked : ImGui::IsItemClicked(), config);
        bool open = TT::BeginStationaryTooltip(hid, config);
        remember_open(str_id, hid, open);
        return open;
    }, nb::arg("str_id"), nb::arg("toggle_on_click").none() = nb::none(), nb::arg("is_clicked").none() = nb::none(),
       nb::arg("config").none() = nb::none(),
       "ImGui::TimedTooltip::BeginStationaryTooltip (extensions/TimedTooltip/imgui_tooltip_ext.h): when True,\n"
       "draw the content, then call end_stationary_tooltip() with the same id. toggle_on_click: as text();\n"
       "is_clicked: None, imgui.is_item_clicked().");
    tt.def("begin_stationary_tooltip_proxy", [stationary_click](nb::handle str_id, bool is_hovered, bool toggle_on_click,
                                                                bool is_clicked, TT::TooltipConfig* config) {
        pgee::enter_nb();
        ImGuiID hid = pgee::nb_id(str_id);
        stationary_click(hid, toggle_on_click, is_clicked, config);
        bool open = TT::BeginStationaryTooltipProxy(hid, is_hovered, config);
        remember_open(str_id, hid, open);
        return open;
    }, nb::arg("str_id"), nb::arg("is_hovered"), nb::arg("toggle_on_click") = false, nb::arg("is_clicked") = false,
       nb::arg("config").none() = nb::none(),
       "ImGui::TimedTooltip::BeginStationaryTooltipProxy (extensions/TimedTooltip/imgui_tooltip_ext.h).\n"
       "toggle_on_click, is_clicked: as text_proxy().");
    tt.def("end_stationary_tooltip", [](nb::handle str_id) {
        pgee::enter_nb();
        if (str_id.is_none()) {
            TT::EndStationaryTooltip();
            return;
        }
        ImGuiID hid;
        if (nb::isinstance<nb::str>(str_id)) {
            auto it = g_open_str_ids.find({ImGui::GetCurrentContext(), nb::cast<std::string>(str_id)});
            if (it == g_open_str_ids.end())
                throw nb::value_error("end_stationary_tooltip(): no matching begin that returned True");
            hid = it->second;
            g_open_str_ids.erase(it);
        } else {
            hid = pgee::nb_id(str_id);
        }
        TT::EndStationaryTooltip(hid);
    }, nb::arg("str_id").none() = nb::none(),
       "ImGui::TimedTooltip::EndStationaryTooltip: str_id=None ends the most recently begun tooltip.");
    tt.def("set_default_tooltip_config", [](TT::TooltipConfig* config) {
        g_default_tooltip_config.reset(config ? new TT::TooltipConfig(*config) : nullptr);
        TT::SetDefaultTooltipConfig(g_default_tooltip_config.get());
    }, nb::arg("config").none(),
       "ImGui::TimedTooltip::SetDefaultTooltipConfig: used by every tooltip without its own (None: ImGee's built-in).\n"
       "A copy is kept: later changes to `config` need another call.");
    tt.def("get_default_tooltip_config", []() -> nb::object {
        if (!g_default_tooltip_config) return nb::none();
        return nb::cast(TT::TooltipConfig(*g_default_tooltip_config));
    }, "ImGui::TimedTooltip::GetDefaultTooltipConfig: a copy of the config set_default_tooltip_config() set, or None.");

    // Tooltips for the preceding item (user decisions 2026-12-24), one function per kind of text:
    //   wrap=False        ImGee's TextUnformatted / TextMDUnformatted: a copy of the config (or of the current one)
    //                     with default_wrap_width = -1 (replaces text_unformatted, text_md_unformatted);
    //   toggle_on_click   True: ImGee's TextLink / TextMDLink, a click shows or hides the tooltip at once (replaces
    //                     text_link, text_md_link); False: never, even after an ImGee widget which marks itself
    //                     click-toggled (imgee.button, icons, badges, knobs ...: ToggleOnClick(false) first);
    //                     None: as the item decides. (Replaces timed_tooltip.toggle_on_click().)
    struct NoWrap {
        TT::TooltipConfig cfg;
        explicit NoWrap(const TT::TooltipConfig* c) : cfg(c ? *c : TT::GetCurrentTooltipConfig()) { cfg.default_wrap_width = -1.0f; }
    };
    tt.def("text", [](const std::string& text, bool wrap, std::optional<bool> toggle_on_click, TT::TooltipConfig* config) {
        pgee::enter_nb();
        if (toggle_on_click == false) TT::ToggleOnClick(false);
        auto show = [&](const TT::TooltipConfig* c) { return toggle_on_click.value_or(false) ? TT::TextLink(text, c) : TT::Text(text, c); };
        if (wrap) return show(config);
        NoWrap nw(config);
        return show(&nw.cfg);
    }, nb::arg("text"), nb::arg("wrap") = true, nb::arg("toggle_on_click").none() = nb::none(),
       nb::arg("config").none() = nb::none(),
       "ImGui::TimedTooltip::Text: a tooltip for the preceding item. wrap=False: never wrapped (TextUnformatted).\n"
       "toggle_on_click: True, a click on the item shows or hides it at once (TextLink); False, never; None, as the\n"
       "item decides (ImGee's clickable widgets do).");
    tt.def("text_md", [](const std::string& text, bool wrap, std::optional<bool> toggle_on_click,
                         TT::TooltipConfig* config) {
        pgee::enter_nb();
        if (toggle_on_click == false) TT::ToggleOnClick(false);
        auto show = [&](const TT::TooltipConfig* c) {
            return toggle_on_click.value_or(false) ? TT::TextMDLink(text, c) : TT::TextMD(text, c); };
        if (wrap) return show(config);
        NoWrap nw(config);
        return show(&nw.cfg);
    }, nb::arg("text"), nb::arg("wrap") = true, nb::arg("toggle_on_click").none() = nb::none(),
       nb::arg("config").none() = nb::none(),
       "ImGui::TimedTooltip::TextMD: a Markdown tooltip for the preceding item. wrap=False: never wrapped\n"
       "(TextMDUnformatted). toggle_on_click: as text().");

    // Proxy tooltips (explicit id and hover state), with the same wrap= / toggle_on_click= as text() / text_md()
    // (user decision 2026-12-24); is_clicked=None: ImGui::IsItemClicked(), as ImGee's simple overloads. Replaces
    // TextProxy / TextProxyToggle / every TextMDProxy form (text_md_proxy defaulted is_clicked to False before).
    // Proxies: no item to follow, so nothing is read from the previous item -- toggle_on_click and is_clicked
    // are the caller's (False: no click handling), as is_hovered is.
    auto proxy = [](bool markdown, nb::handle str_id, bool is_hovered, const std::string& text, bool wrap,
                    bool toggle_on_click, bool is_clicked, TT::TooltipConfig* config) {
        pgee::enter_nb();
        ImGuiID id = pgee::nb_id(str_id);
        if (wrap) return tooltip_proxy(markdown, id, is_hovered, config, is_clicked, toggle_on_click, "%s", text.c_str());
        NoWrap nw(config);
        return tooltip_proxy(markdown, id, is_hovered, &nw.cfg, is_clicked, toggle_on_click, "%s", text.c_str());
    };
    tt.def("text_proxy", [proxy](nb::handle str_id, bool is_hovered, const std::string& text, bool wrap,
                                 bool toggle_on_click, bool is_clicked, TT::TooltipConfig* config) {
        return proxy(false, str_id, is_hovered, text, wrap, toggle_on_click, is_clicked, config);
    }, nb::arg("str_id"), nb::arg("is_hovered"), nb::arg("text"), nb::arg("wrap") = true,
       nb::arg("toggle_on_click") = false, nb::arg("is_clicked") = false, nb::arg("config").none() = nb::none(),
       "ImGui::TimedTooltip::TextProxy: as text(), but not tied to the previous item: str_id (str or int) names the\n"
       "tooltip; is_hovered, is_clicked (a click hides it) and toggle_on_click (a click shows it at once) are yours.");
    tt.def("text_md_proxy", [proxy](nb::handle str_id, bool is_hovered, const std::string& text, bool wrap,
                                    bool toggle_on_click, bool is_clicked, TT::TooltipConfig* config) {
        return proxy(true, str_id, is_hovered, text, wrap, toggle_on_click, is_clicked, config);
    }, nb::arg("str_id"), nb::arg("is_hovered"), nb::arg("text"), nb::arg("wrap") = true,
       nb::arg("toggle_on_click") = false, nb::arg("is_clicked") = false, nb::arg("config").none() = nb::none(),
       "ImGui::TimedTooltip::TextMDProxy: as text_proxy(), with Markdown text.");

    // Markdown: one text() and one text_link() over ImGee's Text, TextWrapped, TextUnformatted (and *Link) and their
    // wrap width forms, as the tooltips (user decision 2026-12-26).
    //   wrap   True: at config.wrap_width, else at imgui.push_text_wrap_pos()'s position (as imgui.text_wrapped), else at
    //          the window's edge; False: never, whatever the config says.
    namespace MD = ImGui::Markdown;
    nb::module_ mdm = nb::borrow<nb::module_>(m.attr("markdown"));
    nb::handle config_type = nb::object(m.attr("MarkdownConfig")).release();     // (kept: the module is never unloaded)
    mdm.def("text", [config_type](const std::string& text, bool wrap, nb::handle config) {
        pgee::enter_nb();
        MarkdownWrap w(wrap, markdown_config(config, config_type));
        if (w.at_window_edge) MD::TextWrapped(text, w.config);
        else MD::Text(text, w.config);
    }, nb::arg("text"), nb::arg("wrap") = true, nb::arg("config").none() = nb::none(),
       "ImGui::Markdown::Text / TextWrapped: draw Markdown at the cursor. wrap=False: lines are never wrapped, whatever\n"
       "config.wrap_width says.");
    mdm.def("text_link", [config_type](const std::string& text, bool wrap, nb::handle config) {
        pgee::enter_nb();
        MarkdownWrap w(wrap, markdown_config(config, config_type));
        return w.at_window_edge ? MD::TextWrappedLink(text, w.config) : MD::TextLink(text, w.config);
    }, nb::arg("text"), nb::arg("wrap") = true, nb::arg("config").none() = nb::none(),
       "ImGui::Markdown::TextLink / TextWrappedLink: as text(), the whole text clickable; see LinkClickResult.");
    mdm.def("button", [](const std::string& label, const std::string& tooltip_markdown, std::optional<ImVec2> size,
                         float tooltip_wrap_width, bool tooltip_allowed) {
        pgee::enter_nb();
        return MD::Button(label, size.value_or(ImVec2(0.0f, 0.0f)), tooltip_markdown, tooltip_wrap_width, tooltip_allowed);
    }, nb::arg("label"), nb::arg("tooltip_markdown") = "", nb::arg("size").none() = nb::none(),
       nb::arg("tooltip_wrap_width") = 400.0f, nb::arg("tooltip_allowed") = true,
       "ImGui::Markdown::Button: a button with a Markdown label, and tooltip.");

    // Host hooks (HostHook above): no context needed, process-wide like ImGee's statics.
    tt.def("set_host_hoverless_pointer_callback", [](std::optional<nb::callable> fn) {
        TT::SetHostHoverlessPointerCallback(nullptr);
        g_hoverless.set(fn);
        if (fn) TT::SetHostHoverlessPointerCallback(&hoverless_trampoline);
    }, nb::arg("fn").none(),
       "ImGui::TimedTooltip::SetHostHoverlessPointerCallback: fn() -> bool, True while the pointer cannot hover (a VR\n"
       "laser wand): click-pinned tooltips then survive the cursor being cleared after a click. None unregisters it.");
    tt.def("get_host_hoverless_pointer_callback", []() {
        return g_hoverless.get(TT::GetHostHoverlessPointerCallback() == &hoverless_trampoline);
    }, "The callable set_host_hoverless_pointer_callback() registered, or None.");
    tt.def("is_host_hoverless_pointer", []() { return TT::IsHostHoverlessPointer(); },
       "ImGui::TimedTooltip::IsHostHoverlessPointer: True when a callback is registered and returns True.");
    tt.def("set_host_window_moving_callback", [](std::optional<nb::callable> fn) {
        TT::SetHostWindowMovingCallback(nullptr);
        g_moving.set(fn);
        if (fn) TT::SetHostWindowMovingCallback(&moving_trampoline);
    }, nb::arg("fn").none(),
       "ImGui::TimedTooltip::SetHostWindowMovingCallback: fn() -> bool, True while the window being drawn is moved or\n"
       "resized: tooltips close and none opens. None unregisters it.");
    tt.def("get_host_window_moving_callback", []() {
        return g_moving.get(TT::GetHostWindowMovingCallback() == &moving_trampoline);
    }, "The callable set_host_window_moving_callback() registered, or None.");
    tt.def("is_host_window_moving", []() { return TT::IsHostWindowMoving(); },
       "ImGui::TimedTooltip::IsHostWindowMoving: True when a callback is registered and returns True.");
}

// Types the generated bindings return: bound before them (runtime.cpp, pgee_create).
void pgee_bind_hand_types(nb::module_& m) {
    // ImGee's LinkClickResult, returned as is by its link widgets (user 2026-12-17). As in C++, testing
    // the result (__bool__ -> operator bool) marks the click handled; a result never tested leaves the
    // click to a following timed tooltip, which then toggles at once.
    nb::class_<ImGui::LinkClickResult>(m, "LinkClickResult",
        "What ImGee's link widgets return: truth-test it for the click (which marks the click handled).")
        .def("__bool__", [](const ImGui::LinkClickResult& r) { return (bool)r; })
        .def_prop_ro("clicked", [](const ImGui::LinkClickResult& r) { return r.clicked; },
                     "Whether it was clicked, without marking the click handled.")
        .def("__repr__", [](const ImGui::LinkClickResult& r) {
            return std::string("LinkClickResult(clicked=") + (r.clicked ? "True" : "False") + ")"; });
}
