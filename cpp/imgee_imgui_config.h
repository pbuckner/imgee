// Dear ImGui configuration (IMGUI_USER_CONFIG). It must give every struct the layout it has in the imgui_bundle
// wheel: see imgui_bundle_cmake/imgui_bundle_config.h and internal/add_imgui.cmake there. CMakeLists.txt also
// defines IMGUI_BUNDLE_PYTHON_API, which imgui.h tests before including this file.
#pragma once

#include <stdexcept>
#include <string>

// ImGui's asserts become C++ exceptions, which nanobind turns into Python RuntimeError: a plugin's
// mistake (e.g. an unbalanced Begin/End) raises in Python instead of aborting X-Plane.
#define IM_ASSERT(_EXPR)                                                                              \
    do {                                                                                              \
        if (!(_EXPR))                                                                                 \
            throw std::runtime_error(std::string("IM_ASSERT( " #_EXPR " )   ---   ") + __FILE__ + ":" \
                                     + std::to_string(__LINE__));                                     \
    } while (0)

// As imgui_bundle's Python build, which the vendored generated bindings were produced for.
#define ImTextureID int                   // the bindings pass texture ids as Python ints
#define ImDrawIdx unsigned int            // 32-bit indices: large draw lists (markdown, tables) need them
#define IMGUI_USE_WCHAR32                 // the full Unicode range (symbols, CJK beyond the BMP)
#define IMGUI_DISABLE_OBSOLETE_FUNCTIONS
