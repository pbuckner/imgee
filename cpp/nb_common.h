// _imgui.imgee: what the generated bindings (generated_imgee.cpp) and the hand-written ones (hand.cpp)
// share -- nanobind, ImGee (through common.h's redirections), and a few conversions.
#pragma once
#include <nanobind/nanobind.h>
#include <nanobind/stl/optional.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/tuple.h>
#include <nanobind/stl/vector.h>

#include <map>
#include <optional>
#include <string>
#include <vector>

#define IMGEE_BINDING_DEMO                  // ImGee's showcase (imgee_demo.h) is bound too
#include "common.h"

namespace nb = nanobind;

namespace pgee {
    // A color argument: an imgui.ImVec4, an (r, g, b[, a]) sequence of floats 0..1, or a packed
    // ImU32 int (imgui.get_color_u32(), xp.makeColor()). See the caster below.
    struct Color { ImVec4 v; };

    // A sequence of str as the `const char* const items[]` ImGee takes (valid for the call).
    struct CStrs {
        std::vector<std::string> keep;
        std::vector<const char*> ptrs;
        explicit CStrs(const std::vector<std::string>& v) : keep(v) { init(); }
        explicit CStrs(const std::optional<std::vector<std::string>>& v) : keep(v ? *v : std::vector<std::string>()), none(!v) { init(); }
        const char* const* data() const { return none ? nullptr : ptrs.data(); }
        size_t size() const { return ptrs.size(); }
    private:
        bool none = false;
        void init() { for (const auto& s : keep) ptrs.push_back(s.c_str()); }
    };

    // For const char* arguments ImGee keeps (not copies): a copy that lives as long as the process.
    const char* intern(const std::string& s);
    const char* intern(const std::optional<std::string>& s);    // None -> nullptr

    // An id given as str (hashed with ImGui::GetID in the current window) or int (an ImGuiID).
    ImGuiID nb_id(nb::handle h);

    // pgee::enter() (see common.h), raising its Python exception through nanobind.
    void enter_nb(bool fonts = true);

    nb::object opt_str(const char* s);                       // nullptr -> None
    // None -> nullopt; a str as is; a sequence of str joined with sep (e.g. file extensions ".json;.ini").
    std::optional<std::string> str_or_seq(nb::handle h, const char* sep);

    constexpr size_t PATH_BUF = 4096;                        // char buffers ImGee fills (file paths)
    void fill(std::vector<char>& buf, const std::string& s);

    // A Python callable called from inside ImGee (Markdown tag handlers, ...): an exception is logged
    // (with its traceback) and swallowed, never thrown through ImGee's C++ in the middle of a frame.
    struct Callback {
        nb::callable fn;
        const char* where;
        Callback(nb::callable f, const char* w) : fn(std::move(f)), where(w) {}
        Callback(const Callback&) = default;
        Callback(Callback&&) = default;
        // ImGee keeps these in static registries (RegisterMarkdownTag ...) destroyed by exit() AFTER Python has
        // finalized: releasing the callable then segfaults (func_dealloc). Leak it instead; the process is ending.
        ~Callback() { if (!Py_IsInitialized()) (void)fn.release(); }
        template <class... A> void operator()(const A&... a) const {
            try {
                fn(a...);
            } catch (nb::python_error& e) {
                e.restore();
                report_callback_error(where);
            } catch (const std::exception& e) {
                log((std::string("[imgee ") + where + "] " + e.what()).c_str());
            }
        }
    };
    inline Callback callback(nb::callable fn, const char* where) { return Callback{std::move(fn), where}; }
}

namespace nanobind { namespace detail {
template <> struct type_caster<pgee::Color> {
    NB_TYPE_CASTER(pgee::Color, const_name("Color"))

    bool from_python(handle src, uint8_t, cleanup_list*) noexcept {
        try {
            value.v = pgee::color(src.ptr());
            return true;
        } catch (...) {
            PyErr_Clear();
            return false;
        }
    }
    static handle from_cpp(const pgee::Color& c, rv_policy, cleanup_list* cl) noexcept {
        return make_caster<ImVec4>::from_cpp(c.v, rv_policy::copy, cl);
    }
};
}}

// The bindings: generated_imgee.cpp, then hand.cpp (which may replace generated functions).
void pgee_bind_generated(nb::module_& m);
void pgee_bind_hand(nb::module_& m);
void pgee_bind_hand_types(nb::module_& m);
namespace pgee {
// MarkdownConfig::setClipboardTextFn for every config: does nothing (ImGee then calls ImGui::SetClipboardText,
// which goes to the window's clipboard hooks); set only so ImGee draws its code-block Copy button enabled.
void markdown_clipboard_marker(const char* text, void* user_data);
}   // before pgee_bind_generated: types it returns
