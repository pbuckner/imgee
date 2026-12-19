// imgee._imgee: ImGee and its bindings, for the ImGui inside the imgui_bundle wheel.
//
// The module contains a private copy of ImGui's C++ core (the same version, the same configuration) that works on
// imgui_bundle's contexts: linking to imgui_bundle's own copy is impossible on Windows, which exports none of it.
// That is only sound if every struct has the same layout on both sides, so import refuses anything else.
#include "nb_common.h"

void pgee_create(nb::module_& imgee, nb::module_& imgui);      // runtime.cpp

[[noreturn]] static void refuse(const std::string& why) {
    std::string msg = "imgee was built for the imgui-bundle " IMGEE_BUNDLE_VERSION " wheel: " + why;
    throw nb::import_error(msg.c_str());
}

static void check_bundle(nb::module_& imgui) {
    std::string version = nb::cast<std::string>(imgui.attr("get_version")());
    if (version != IMGUI_VERSION)
        refuse("this one has Dear ImGui " + version + ", not " IMGUI_VERSION);
    try {
        imgui.attr("debug_check_version_and_data_layout")(IMGUI_VERSION, sizeof(ImGuiIO), sizeof(ImGuiStyle), sizeof(ImVec2),
                                                          sizeof(ImVec4), sizeof(ImDrawVert), sizeof(ImDrawIdx));
    } catch (nb::python_error& e) {
        refuse(std::string("ImGui's data layout differs: ") + e.what());
    }
    // nanobind shares types between modules only if its internals version and the C++ ABI are the same
    if (!nb::type<ImGuiContext>().is_valid() || !nb::type<ImVec2>().is_valid())
        refuse("nanobind does not share its types (another nanobind internals version, or another C++ compiler)");
}

// For the tests: fields of the current context as THIS module sees them, most of them far into ImGuiContext and so
// after its std::function (whose size differs between compilers). They must equal what imgui_bundle reports.
static nb::dict layout_probe() {
    pgee::enter_nb();
    ImGuiContext& g = *ImGui::GetCurrentContext();
    nb::dict d;
    d["frame_count"] = g.FrameCount;
    d["dim_bg_ratio"] = g.DimBgRatio;
    d["drag_drop_accept_frame_count"] = g.DragDropAcceptFrameCount;
    d["tooltip_override_count"] = (int)g.TooltipOverrideCount;
    d["framerate_sec_per_frame_idx"] = g.FramerateSecPerFrameIdx;
    d["framerate_sec_per_frame_count"] = g.FramerateSecPerFrameCount;
    d["framerate_sec_per_frame_accum"] = g.FramerateSecPerFrameAccum;
    d["want_capture_mouse_next_frame"] = g.WantCaptureMouseNextFrame;
    return d;
}

NB_MODULE(_imgee, m) {
    nb::set_leak_warnings(false);
    nb::module_ imgui = nb::cast<nb::module_>(nb::module_::import_("imgui_bundle").attr("imgui"));
    check_bundle(imgui);
    // The core's only global state besides the context and the allocators: its word-wrap table, which is otherwise
    // filled when a font atlas is built -- in imgui_bundle's copy, never in ours. Without it, text wraps mid-word.
    ImTextInitClassifiers();
    pgee_create(m, imgui);
    m.def("_layout_probe", &layout_probe);
}
