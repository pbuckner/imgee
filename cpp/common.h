// _imgui.imgee: ImGee (https://github.com/slgoldberg/ImGee, the XPython/ImGee submodule, unmodified)
// for Python, compiled into XPPython3's _imgui module next to the ImGui it draws with. Shared
// declarations for the bindings (generated_imgee.cpp -- written by gen/gen_imgee.py from ImGee's
// headers -- and hand.cpp) and their runtime (runtime.cpp).
#pragma once
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <structmember.h>

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include <string>
#include <vector>

#include "imgui.h"
#include "imgui_internal.h"
#include "imgui193_compat.h"

// ImGee reaches outside the process in two ways (see runtime.cpp):
//   * links: OpenURL() runs system("open \"<url>\" &") / ("xdg-open ...") on macOS / Linux, and
//     ShellExecuteA (looked up with GetProcAddress) on Windows. A quote in a URL from Markdown
//     content would run shell commands, and any link could launch a program. Here links go to
//     pgee::open_url(): web pages open in the browser (Python's webbrowser), local documents only
//     if they are a document type, and nothing else.
//   * remote images, only in document_viewer() (elsewhere Markdown draws registered images only, see hand.cpp):
//     downloaded with libcurl on macOS / Linux, WinINet on Windows. If libcurl fails, ImGee would also try
//     popen("curl ... '<url>'"): refused, a shell command is not needed.
int   pgee_safe_system(const char* command);
FILE* pgee_no_popen(const char* command, const char* mode);
#if defined(_WIN32)
#include <process.h>      // declares system(): must come before the macro below
// windows.h first, as ImGee includes it, so the GetProcAddress macro below does not rename its
// declaration -- only ImGee's calls.
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
FARPROC WINAPI pgee_GetProcAddress(HMODULE module, LPCSTR name);
#define GetProcAddress pgee_GetProcAddress
#endif
// imgui_bundle's own imgui_knobs registers a C++ type of this name with nanobind, and a duplicate aborts the
// process ("refusing to add duplicate key"). Renamed for the whole module; Python still sees KnobFlags_.
#define ImGuiKnobFlags_ ImGeeKnobFlags_
#define ImGuiKnobFlags  ImGeeKnobFlags
#define system pgee_safe_system
#define popen  pgee_no_popen
#define IMGUI_DISABLE_DOC_VIEWER        // included below (this name: ImGee copies IMGEE_DISABLE_... to another macro)
#include "imgee.h"
#undef IMGUI_DISABLE_DOC_VIEWER
// The document viewer loads images (web, files) itself, with ImGee's DefaultMarkdownImageCallback, which needs a
// host that can create a texture at once. hand.cpp's callback goes around it, with ImGui's managed textures.
namespace ImGui { namespace MarkdownImageService {
    MarkdownImageData pgee_DocumentImageCallback(MarkdownLinkCallbackData data);
} }
#define DefaultMarkdownImageCallback pgee_DocumentImageCallback
#include "extensions/DocViewer/imgui_doc_viewer.h"
#undef DefaultMarkdownImageCallback
#ifdef IMGEE_BINDING_DEMO               // nb_common.h: ImGee's showcase, under the same rules
#include "imgee_demo.h"
#endif
#undef system
#undef popen
#if defined(_WIN32)
#undef GetProcAddress
#endif

// ---- Python glue ---------------------------------------------------------------------------

namespace pgee {
    struct PyError {};                                  // a Python exception is already set

    // Called on entry to every binding: notices ImGui context switches (each xp_imgui window has
    // its own context and font atlas), swaps in that context's ImGee font roles, and on a
    // context's first use registers the shutdown hook that drops its ImGee state.
    // fonts=false: the call assigns fonts itself (set_font_role ...): no automatic fonts for this context.
    void enter(bool fonts = true);

    // conversions (throw PyError with an exception set)
    ImVec2   vec2(PyObject* o);                               // ImVec2, (x, y)
    bool     opt_vec2(PyObject* o, ImVec2* out);              // None -> false
    ImVec4   color(PyObject* o);                              // ImVec4, (r, g, b[, a]), ImU32 int
    bool     opt_color(PyObject* o, ImVec4* out);
    ImGuiID  id(PyObject* o);                                 // int, or str hashed with GetID()
    std::string str(PyObject* o);                             // str -> UTF-8
    std::vector<std::string> strings(PyObject* seq);         // sequence of str

    // Python callables called from inside ImGui code: errors are logged, never raised through C++.
    void report_callback_error(const char* where);
    void log(const char* msg);
    bool open_url(const std::string& url);                    // see the redirections above

    // per-context state of the binding layer, dropped when the context is destroyed
    void forget_context_images(ImGuiContext* ctx);            // hand.cpp
    void forget_context_tooltips(ImGuiContext* ctx);          // hand.cpp
    void forget_context_demo(ImGuiContext* ctx);              // runtime.cpp

    PyObject* imgui_module();                                 // XPPython3's imgui (borrowed)
    size_t live_context_count();                              // contexts with ImGee state (diagnostic)

    // ImGee's Roboto fonts (bold, italic, bold-italic, mono) as the current context's font roles. The folder is set
    // once, from Python (imgee.FONT_DIR). size <= 0: the style's current font size. False if a file is missing.
    void set_font_dir(const std::string& dir);
    bool load_fonts(float size);
}
