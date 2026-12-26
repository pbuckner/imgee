// _imgui.imgee: the runtime under the bindings (generated_imgee.cpp, hand.cpp) -- conversions, ImGee's
// per-context state, and the module's creation.
//
// ImGee is compiled into _imgui together with the ImGui it draws with, so it simply calls ImGui.
// What this file adds is lifecycle and safety:
//   * ImGee keeps state per ImGui context (each xp_imgui window has one). On a context's first use
//     an ImGui shutdown hook is registered on it; DestroyContext() runs it and all of that
//     context's ImGee state is dropped (see on_context_shutdown). No host involvement is needed.
//   * Links ImGee opens are checked, and opened without a shell (see common.h).
#include "nb_common.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cerrno>
#include <map>
#include <set>

static PyObject* g_imgui = nullptr;           // XPPython3's imgui (_imgui.imgui)
static PyObject* g_ImVec2 = nullptr;
static PyObject* g_ImVec4 = nullptr;
static PyObject* g_webbrowser = nullptr;      // looked up per call, so webbrowser.open can be replaced
static PyObject* g_xp_log = nullptr;          // XPPython3.xp.log, imported on first use
static bool g_xp_log_tried = false;

PyObject* pgee::imgui_module() { return g_imgui; }

// ---- links, and ImGee's other ways out of the process -------------------------------------------

// Local documents a link may open: things a viewer shows, never something that runs.
static bool is_document(const std::string& path) {
    static const char* const EXTS[] = {"pdf", "txt", "md", "markdown", "html", "htm", "png", "jpg", "jpeg",
                                       "gif", "svg", "csv", "json", "log", "rtf"};
    size_t dot = path.rfind('.');
    size_t sep = path.find_last_of("/\\");
    if (dot == std::string::npos || (sep != std::string::npos && dot < sep)) return false;
    std::string ext = path.substr(dot + 1);
    std::transform(ext.begin(), ext.end(), ext.begin(), [](unsigned char c) { return (char)std::tolower(c); });
    for (const char* e : EXTS)
        if (ext == e) return true;
    return false;
}

// Web pages open in the browser; a local path (or file:// URL) only if it is a document; anything
// else (another scheme, a program, a folder) is refused with a log line.
bool pgee::open_url(const std::string& target) {
    std::string url = target;
    bool web = url.rfind("http://", 0) == 0 || url.rfind("https://", 0) == 0;
    if (!web) {
        std::string path = url.rfind("file://", 0) == 0 ? url.substr(7) : url;
        bool other_scheme = path.find("://") != std::string::npos
            || (path.find(':') != std::string::npos && path.find(':') > 1);     // "mailto:", not "C:"
        if (other_scheme || !is_document(path)) {
            log(("[imgee] link not opened (only web pages and documents open): " + target).c_str());
            return false;
        }
        url = "file://" + path;
    }
    if (!g_webbrowser) return false;
    PyObject* r = PyObject_CallMethod(g_webbrowser, "open", "s", url.c_str());
    if (!r) { report_callback_error("open_url"); return false; }
    bool ok = PyObject_IsTrue(r) == 1;
    Py_DECREF(r);
    return ok;
}

// macOS / Linux: ImGee's OpenURL builds `open "<target>" &` or `xdg-open "<target>" &`. Take the
// target from between the first and last double quote and open it without a shell.
int pgee_safe_system(const char* command) {
    if (!command) return 0;                                 // "is a shell available?" -> no
    std::string cmd(command);
    size_t a = cmd.find('"'), b = cmd.rfind('"');
    if (a == std::string::npos || b == std::string::npos || b <= a + 1) return 1;
    return pgee::open_url(cmd.substr(a + 1, b - a - 1)) ? 0 : 1;
}

// macOS / Linux: no images through a `curl` shell command (ImGee tries libcurl first, which is enough).
FILE* pgee_no_popen(const char*, const char*) { errno = ENOSYS; return nullptr; }

#if defined(_WIN32)
// Windows: ImGee looks up ShellExecuteA (links) with GetProcAddress.
static HINSTANCE WINAPI pgee_ShellExecuteA(HWND, LPCSTR, LPCSTR file, LPCSTR, LPCSTR, INT) {
    bool ok = file && pgee::open_url(file);
    return (HINSTANCE)(INT_PTR)(ok ? 33 : 2);               // > 32 is success; 2 = ERROR_FILE_NOT_FOUND
}

FARPROC WINAPI pgee_GetProcAddress(HMODULE module, LPCSTR name) {
    if (HIWORD((ULONG_PTR)name) != 0) {                    // a name, not an ordinal
        if (strcmp(name, "ShellExecuteA") == 0) return (FARPROC)&pgee_ShellExecuteA;
    }
    return GetProcAddress(module, name);                    // (not the macro: common.h #undef'd it)
}
#endif

// ---- helpers ------------------------------------------------------------------------------------

void pgee::log(const char* msg) {
    if (!g_xp_log_tried) {                                  // optional: plain stderr outside X-Plane
        g_xp_log_tried = true;
        PyObject* xp = PyImport_ImportModule("XPPython3.xp");
        if (xp) { g_xp_log = PyObject_GetAttrString(xp, "log"); Py_DECREF(xp); }
        PyErr_Clear();
    }
    if (g_xp_log) {
        PyObject* r = PyObject_CallFunction(g_xp_log, "s", msg);
        if (r) { Py_DECREF(r); return; }
        PyErr_Clear();
    }
    PySys_WriteStderr("%s\n", msg);
}

void pgee::report_callback_error(const char* where) {
    PyObject *t, *v, *tb;
    PyErr_Fetch(&t, &v, &tb);
    PyErr_NormalizeException(&t, &v, &tb);
    PyObject* mod = PyImport_ImportModule("traceback");
    PyObject* lines = mod ? PyObject_CallMethod(mod, "format_exception", "OOO", t ? t : Py_None, v ? v : Py_None,
                                                tb ? tb : Py_None) : nullptr;
    PyObject* sep = PyUnicode_FromString("");
    PyObject* text = (lines && sep) ? PyUnicode_Join(sep, lines) : nullptr;
    std::string msg = std::string("[imgee ") + where + "] " + (text ? PyUnicode_AsUTF8(text) : "error in a Python callback");
    PyErr_Clear();
    Py_XDECREF(text); Py_XDECREF(sep); Py_XDECREF(lines); Py_XDECREF(mod);
    Py_XDECREF(t); Py_XDECREF(v); Py_XDECREF(tb);
    log(msg.c_str());
}

static float attr_float(PyObject* o, const char* name) {
    PyObject* v = PyObject_GetAttrString(o, name);
    if (!v) throw pgee::PyError();
    double d = PyFloat_AsDouble(v);
    Py_DECREF(v);
    if (d == -1.0 && PyErr_Occurred()) throw pgee::PyError();
    return (float)d;
}

static float seq_float(PyObject* seq, Py_ssize_t i) {
    PyObject* v = PySequence_GetItem(seq, i);
    if (!v) throw pgee::PyError();
    double d = PyFloat_AsDouble(v);
    Py_DECREF(v);
    if (d == -1.0 && PyErr_Occurred()) throw pgee::PyError();
    return (float)d;
}

ImVec2 pgee::vec2(PyObject* o) {
    if (PyObject_TypeCheck(o, (PyTypeObject*)g_ImVec2)) return ImVec2(attr_float(o, "x"), attr_float(o, "y"));
    if (PySequence_Check(o) && !PyUnicode_Check(o) && PySequence_Size(o) == 2) return ImVec2(seq_float(o, 0), seq_float(o, 1));
    PyErr_Clear();
    PyErr_Format(PyExc_TypeError, "expected an ImVec2 or (x, y), not %.100s", Py_TYPE(o)->tp_name);
    throw PyError();
}

bool pgee::opt_vec2(PyObject* o, ImVec2* out) {
    if (!o || o == Py_None) return false;
    *out = vec2(o);
    return true;
}

ImVec4 pgee::color(PyObject* o) {
    if (PyObject_TypeCheck(o, (PyTypeObject*)g_ImVec4))
        return ImVec4(attr_float(o, "x"), attr_float(o, "y"), attr_float(o, "z"), attr_float(o, "w"));
    if (PyLong_Check(o)) {
        unsigned long c = PyLong_AsUnsignedLongMask(o);
        if (PyErr_Occurred()) throw PyError();
        return ImGui::ColorConvertU32ToFloat4((ImU32)c);
    }
    if (PySequence_Check(o) && !PyUnicode_Check(o)) {
        Py_ssize_t n = PySequence_Size(o);
        if (n == 3 || n == 4)
            return ImVec4(seq_float(o, 0), seq_float(o, 1), seq_float(o, 2), n == 4 ? seq_float(o, 3) : 1.0f);
    }
    PyErr_Clear();
    PyErr_Format(PyExc_TypeError, "expected a color (ImVec4, (r, g, b[, a]) or ImU32), not %.100s", Py_TYPE(o)->tp_name);
    throw PyError();
}

bool pgee::opt_color(PyObject* o, ImVec4* out) {
    if (!o || o == Py_None) return false;
    *out = color(o);
    return true;
}

std::string pgee::str(PyObject* o) {
    Py_ssize_t n;
    const char* s = PyUnicode_Check(o) ? PyUnicode_AsUTF8AndSize(o, &n) : nullptr;
    if (!s) {
        if (!PyErr_Occurred()) PyErr_Format(PyExc_TypeError, "expected a str, not %.100s", Py_TYPE(o)->tp_name);
        throw PyError();
    }
    return std::string(s, (size_t)n);
}

std::vector<std::string> pgee::strings(PyObject* seq) {
    PyObject* fast = PySequence_Fast(seq, "expected a sequence of str");
    if (!fast) throw PyError();
    std::vector<std::string> out;
    Py_ssize_t n = PySequence_Fast_GET_SIZE(fast);
    try {
        for (Py_ssize_t i = 0; i < n; i++) out.push_back(str(PySequence_Fast_GET_ITEM(fast, i)));
    } catch (...) { Py_DECREF(fast); throw; }
    Py_DECREF(fast);
    return out;
}

ImGuiID pgee::id(PyObject* o) {
    if (PyUnicode_Check(o)) return ImGui::GetID(str(o).c_str());
    unsigned long v = PyLong_AsUnsignedLongMask(o);
    if (PyErr_Occurred()) throw PyError();
    return (ImGuiID)v;
}


// ---- per-context state ----------------------------------------------------------------------------
// ImGee keeps its 13 font roles in one global table, but fonts belong to a context's atlas: the
// table is saved and restored per context. Everything else ImGee keeps per context is dropped by
// the shutdown hook below.

typedef std::array<ImFont*, (size_t)ImGui::ImFontRole::Count> RoleTable;
static std::map<ImGuiContext*, RoleTable> g_roles;
static ImGuiContext* g_last_ctx = nullptr;
static std::set<ImGuiContext*> g_hooked;           // contexts with our shutdown hook
static std::set<ImGuiContext*> g_fonts_decided;    // contexts whose fonts need no more thought: see auto_fonts()
static std::string g_font_dir;                     // imgee.FONT_DIR

static void forget_context_fonts(ImGuiContext* ctx) {
    g_roles.erase(ctx);
    g_fonts_decided.erase(ctx);
    if (ctx == g_last_ctx) {
        for (size_t i = 0; i < (size_t)ImGui::ImFontRole::Count; i++)
            ImGui::Detail::GetFontRoleSlot((ImGui::ImFontRole)i) = nullptr;
        g_last_ctx = nullptr;
    }
}

template <class Map> static void erase_ctx_keys(Map& m, ImGuiContext* ctx) {   // keys {ctx, id}
    for (auto it = m.begin(); it != m.end();)
        it = (it->first.ctx == ctx) ? m.erase(it) : std::next(it);
}

// ImGee's showcase (imgee_demo.h) keeps per-window state keyed by {context, id}.
void pgee::forget_context_demo(ImGuiContext* ctx) {
    auto& m = ImGeeDemoDetail::GetDemoStateMap();
    for (auto it = m.begin(); it != m.end();)
        it = (it->first.ctx == ctx) ? m.erase(it) : std::next(it);
}

// ImGuiContextHookType_Shutdown: called by DestroyContext() with `ctx` current, before ImGui frees
// anything. Drops every piece of ImGee state that belongs to the context.
//
// imgui_bundle's ImGui calls this with ITS current context set to ctx. Our private copy of ImGui's core has its
// own current-context variable, which may name another window: point it at ctx for the cleanup (some of ImGee's
// maps are looked up by current context), then back, and never leave it on the freed context.
static void on_context_shutdown(ImGuiContext* ctx, ImGuiContextHook*) {
    ImGuiContext* previous = ImGui::GetCurrentContext();
    ImGui::SetCurrentContext(ctx);
    pgee::forget_context_images(ctx);
    pgee::forget_context_tooltips(ctx);
    forget_context_fonts(ctx);
    namespace TD = ImGui::TimedTooltip::Detail;
    TD::GetActiveTooltipIdStackMap().erase(ctx);
    ImGui::TimedTooltip::GetTooltipStateMap().clear();       // the current (= dying) context's map
    erase_ctx_keys(ImGui::Detail::GetPopupStateMap(), ctx);
    erase_ctx_keys(ImGui::Detail::GetMenuStripStateMap(), ctx);
    ImGui::Detail::GetActiveMenuStripStackMap().erase(ctx);
    ImGui::Detail::GetWheelGestureLockMap().erase(ctx);        // (mouse-wheel gesture ownership)
    ImGui::Detail::GetDiscreteWheelRatchetMap().erase(ctx);    // (discrete-step wheel ratchet)
    ImGui::Detail::LinkClickToggleState& lc = ImGui::Detail::GetLinkClickToggleState();
    if (lc.context == ctx || lc.menu_active_context == ctx || lc.wheel_latch_context == ctx)
        lc = ImGui::Detail::LinkClickToggleState();
    pgee::forget_context_demo(ctx);
    g_hooked.erase(ctx);
    ImGui::SetCurrentContext(previous == ctx ? nullptr : previous);
}

// ImGee's Markdown renderer takes its bold, italic, mono and heading fonts from MarkdownConfig only, never
// from the font roles, and with no default config it renders with a MarkdownConfig{} that has none: every
// **bold**, *italic* and # heading came out in the body font. So the default config carries the current
// window's EXPLICITLY assigned roles (not GetFont(), whose fallback can pick an arbitrary atlas slot);
// an unassigned role leaves its field null, as before. Refreshed on every enter(): set_font_role() may
// have changed a role since the last call.
void pgee::markdown_clipboard_marker(const char*, void*) {}

static void sync_markdown_fonts() {
    static ImGui::MarkdownConfig cfg;
    using R = ImGui::ImFontRole;
    auto slot = [](R r) { return ImGui::Detail::GetFontRoleSlot(r); };
    auto first = [](ImFont* a, ImFont* b) { return a ? a : b; };
    cfg.regularFont = slot(R::Regular);
    cfg.boldFont = slot(R::Bold);
    cfg.italicFont = slot(R::Italic);
    cfg.boldItalicFont = slot(R::BoldItalic);
    cfg.monoFont = slot(R::Monospace);
    // Headings: the window's own role fonts at their own size; else the bold font, scaled (ImGee's
    // ApplyProportionalHeadings ratios). Never left unset: ImGee would then take atlas slots 4 and 1 for
    // BoldLarge and Title, whatever fonts those are.
    ImFont* own[] = {first(slot(R::Heading1), slot(R::BoldLarge)), first(slot(R::Heading2), slot(R::Title)),
                     slot(R::Heading3)};
    const float scales[] = {1.50f, 1.25f, 1.12f};
    for (int i = 0; i < 3; i++) {
        cfg.headingFormats[i].font = first(own[i], cfg.boldFont);
        cfg.headingFormats[i].scale = own[i] ? 0.0f : scales[i];
    }
    cfg.h1Font = own[0];
    cfg.h2Font = own[1];
    cfg.h3Font = own[2];
    // Hover tooltips on Markdown links and images: ImGee calls MarkdownConfig::tooltipCallback only when it is
    // set, and it defaults to NULL. Its own default shows an image's alt text (v1.5.3+), "Jump to section" for
    // #anchors, "Open document" for file:/local:/.pdf links and "Open in browser" + the URL for web links, in a
    // stationary TimedTooltip.
    cfg.tooltipCallback = &ImGui::defaultMarkdownTooltipCallback;
    // Code-block Copy: ImGee enables its button only when this is set (a compile-time platform check otherwise,
    // which ignores the clipboard hooks xp_imgui installs in every window); the copy itself is ImGui's.
    cfg.setClipboardTextFn = &pgee::markdown_clipboard_marker;
    ImGui::SetDefaultMarkdownConfig(&cfg);
}

// imgui_bundle's current context. Its ImGui and ours are separate copies of the code working on the same data,
// so every entry adopts its context first. (nanobind's shared type registry is what makes the cast possible.)
static ImGuiContext* bundle_context() {
    static PyObject* get = nullptr;                     // imgui.get_current_context, never released
    if (!get && !(get = PyObject_GetAttrString(g_imgui, "get_current_context"))) throw nb::python_error();
    nb::object c = nb::steal(PyObject_CallNoArgs(get));
    if (!c.is_valid()) throw nb::python_error();
    return c.is_none() ? nullptr : nb::cast<ImGuiContext*>(c);
}

// ---- ImGee's own fonts ---------------------------------------------------------------------------------
// Without font roles, Markdown shows **bold** in the body font and *italic* greyed out. So the first imgee call made
// inside a frame, in a window (context) with no font role at all, loads ImGee's Roboto set (load_fonts). A window
// that sets its own roles before its first frame (xp_imgui's do) is left alone.

void pgee::set_font_dir(const std::string& dir) { g_font_dir = dir; }

bool pgee::load_fonts(float size) {
    ImGuiContext* ctx = ImGui::GetCurrentContext();
    if (!ctx || g_font_dir.empty()) return false;
    g_fonts_decided.insert(ctx);
    if (size <= 0.0f) size = ImGui::GetStyle().FontSizeBase > 0.0f ? ImGui::GetStyle().FontSizeBase : 16.0f;
    using R = ImGui::ImFontRole;
    // Every role ImGee would otherwise guess by atlas slot (GetFont's slots 0..8, not our order): an unset Small
    // came out italic, an unset BoldLarge monospaced.
    struct RoleFont { R role; const char* file; float scale; };
    const RoleFont fonts[] = {{R::Bold, "Roboto-Bold.ttf", 1.0f}, {R::Italic, "Roboto-Italic.ttf", 1.0f},
                              {R::BoldItalic, "Roboto-BoldItalic.ttf", 1.0f},
                              {R::Monospace, "RobotoMono-Regular.ttf", 1.0f},
                              {R::Small, "Roboto-Regular.ttf", 0.85f}, {R::Title, "Roboto-Bold.ttf", 1.25f},
                              {R::BoldLarge, "Roboto-Bold.ttf", 1.5f}, {R::Heading3, "Roboto-Bold.ttf", 1.12f}};
    bool all = true;
    for (const auto& f : fonts) {
        std::string path = g_font_dir + "/" + f.file;
        FILE* fp = fopen(path.c_str(), "rb");                // (a missing file would be an ImGui error)
        if (!fp) { all = false; continue; }
        fclose(fp);
        ImFont* font = ImGui::GetIO().Fonts->AddFontFromFileTTF(path.c_str(), size * f.scale);
        if (font) ImGui::Detail::GetFontRoleSlot(f.role) = font;
        else all = false;
    }
    ImGui::Detail::GetFontRoleSlot(R::MonospaceMedium) = ImGui::Detail::GetFontRoleSlot(R::Monospace);
    return all;
}

static void auto_fonts(ImGuiContext* ctx) {
    if (g_fonts_decided.count(ctx)) return;
    for (size_t i = 0; i < (size_t)ImGui::ImFontRole::Count; i++)
        if (ImGui::Detail::GetFontRoleSlot((ImGui::ImFontRole)i)) { g_fonts_decided.insert(ctx); return; }
    if (ctx->WithinFrameScope) pgee::load_fonts(0.0f);     // (outside a frame: maybe the host is setting fonts up)
}

void pgee::enter(bool fonts) {
    ImGuiContext* ctx = bundle_context();
    ImGui::SetCurrentContext(ctx);
    if (!ctx) { PyErr_SetString(PyExc_RuntimeError, "imgee: no current ImGui context"); throw PyError(); }      // first: g_last_ctx may be null too
    if (ctx == g_last_ctx) {
        if (fonts) auto_fonts(ctx); else g_fonts_decided.insert(ctx);
        sync_markdown_fonts();
        return;
    }
    if (g_hooked.insert(ctx).second) {
        ImGuiContextHook hook;
        hook.Type = ImGuiContextHookType_Shutdown;
        hook.Callback = &on_context_shutdown;
        ImGui::AddContextHook(ctx, &hook);
    }
    RoleTable cur;
    for (size_t i = 0; i < cur.size(); i++) cur[i] = ImGui::Detail::GetFontRoleSlot((ImGui::ImFontRole)i);
    if (g_last_ctx) g_roles[g_last_ctx] = cur;
    auto it = g_roles.find(ctx);
    for (size_t i = 0; i < cur.size(); i++)
        ImGui::Detail::GetFontRoleSlot((ImGui::ImFontRole)i) = (it != g_roles.end()) ? it->second[i] : nullptr;
    g_last_ctx = ctx;
    if (fonts) auto_fonts(ctx); else g_fonts_decided.insert(ctx);
    sync_markdown_fonts();
}

size_t pgee::live_context_count() { return g_hooked.size(); }

// ---- nanobind helpers (nb_common.h) ----------------------------------------------------------------

const char* pgee::intern(const std::string& s) {
    static std::set<std::string> pool;          // never freed: ImGee keeps these pointers for good
    return pool.insert(s).first->c_str();
}

const char* pgee::intern(const std::optional<std::string>& s) { return s ? intern(*s) : nullptr; }

ImGuiID pgee::nb_id(nb::handle h) {
    try {
        return id(h.ptr());
    } catch (const PyError&) {
        throw nb::python_error();
    }
}

void pgee::enter_nb(bool fonts) {
    try {
        enter(fonts);
    } catch (const PyError&) {
        throw nb::python_error();
    }
}

nb::object pgee::opt_str(const char* s) { return s ? nb::object(nb::str(s)) : nb::none(); }

std::optional<std::string> pgee::str_or_seq(nb::handle h, const char* sep) {
    if (h.is_none()) return std::nullopt;
    if (nb::isinstance<nb::str>(h)) return std::string(nb::cast<std::string>(h));
    if (!PySequence_Check(h.ptr())) throw nb::type_error("expected a str, a sequence of str, or None");
    std::string out;
    for (nb::handle item : nb::iter(h)) {
        if (!nb::isinstance<nb::str>(item)) throw nb::type_error("expected a str, a sequence of str, or None");
        if (!out.empty()) out += sep;
        out += nb::cast<std::string>(item);
    }
    return out;
}

void pgee::fill(std::vector<char>& buf, const std::string& s) {
    size_t n = std::min(s.size(), buf.size() - 1);
    memcpy(buf.data(), s.data(), n);
    buf[n] = 0;
}

// ---- the module --------------------------------------------------------------------------------------

void pgee_create(nb::module_& m, nb::module_& imgui) {
    g_imgui = imgui.ptr();
    Py_INCREF(g_imgui);
    if (!(g_ImVec2 = PyObject_GetAttrString(g_imgui, "ImVec2")) || !(g_ImVec4 = PyObject_GetAttrString(g_imgui, "ImVec4")))
        throw nb::python_error();
    if (!(g_webbrowser = PyImport_ImportModule("webbrowser"))) throw nb::python_error();
    m.attr("IMGEE_VERSION") = IMGEE_VERSION;
    m.attr("IMGEE_VERSION_NUM") = IMGEE_VERSION_NUM;
    pgee_bind_hand_types(m);
    pgee_bind_generated(m);
    pgee_bind_hand(m);
}
