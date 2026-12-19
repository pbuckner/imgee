cmake_minimum_required(VERSION 3.18...3.31)
project(imgee LANGUAGES CXX)

# These three move together. The wheel works with exactly one imgui-bundle release, so for a new one:
#   * IMGEE_BUNDLE_VERSION: the release (and `dependencies` in pyproject.toml)
#   * IMGUI_COMMIT:         its external/imgui/imgui submodule
#   * nanobind in pyproject.toml: one with the same NB_INTERNALS_VERSION as the wheel (the tests check)
set(IMGEE_BUNDLE_VERSION 1.93.101)
set(IMGUI_COMMIT 3956d8a2d8cc88907aa213080fe9c02a0f31ffed)     # pthom/imgui, ImGui 1.93.1
set(IMGEE_COMMIT 60e5ecfa8f8e4b455bbe5185f91299ea385e9dff)     # slgoldberg/ImGee v1.7.1

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release)
endif()
if(MINGW)
    message(FATAL_ERROR "imgui-bundle's Windows wheel is built with MSVC: imgee must be too (MSVC or clang-cl)")
endif()

find_package(Python 3.12 REQUIRED COMPONENTS Interpreter Development.Module)
find_package(nanobind CONFIG REQUIRED)

# To build from local checkouts: -DFETCHCONTENT_SOURCE_DIR_IMGUI=... -DFETCHCONTENT_SOURCE_DIR_IMGEE_CPP=...
include(FetchContent)
FetchContent_Declare(imgui GIT_REPOSITORY https://github.com/pthom/imgui.git GIT_TAG ${IMGUI_COMMIT})
FetchContent_Declare(imgee_cpp GIT_REPOSITORY https://github.com/slgoldberg/ImGee.git GIT_TAG ${IMGEE_COMMIT})
FetchContent_MakeAvailable(imgui imgee_cpp)

# NB_STATIC, and no NB_DOMAIN: imgee has to join imgui_bundle's (default) nanobind domain.
nanobind_add_module(_imgee NB_STATIC
    cpp/module.cpp cpp/runtime.cpp cpp/generated_imgee.cpp cpp/hand.cpp
    ${imgee_cpp_SOURCE_DIR}/imgee_stb_image.cpp
    ${imgui_SOURCE_DIR}/imgui.cpp ${imgui_SOURCE_DIR}/imgui_draw.cpp ${imgui_SOURCE_DIR}/imgui_widgets.cpp
    ${imgui_SOURCE_DIR}/imgui_tables.cpp ${imgui_SOURCE_DIR}/imgui_demo.cpp ${imgui_SOURCE_DIR}/imgui_stacklayout.cpp
    ${imgui_SOURCE_DIR}/misc/cpp/imgui_stdlib.cpp)
target_include_directories(_imgee PRIVATE cpp ${imgui_SOURCE_DIR} ${imgee_cpp_SOURCE_DIR})
target_compile_definitions(_imgee PRIVATE
    IMGUI_BUNDLE_PYTHON_API "IMGUI_USER_CONFIG=\"imgee_imgui_config.h\""
    IMGEE_EXTERNAL_STB_IMAGE IMGEE_NO_IMGWINDOW_BRIDGE
    "IMGEE_BUNDLE_VERSION=\"${IMGEE_BUNDLE_VERSION}\"")
# Our copy of ImGui must stay private: never bind to, or replace, imgui_bundle's.
set_target_properties(_imgee PROPERTIES CXX_VISIBILITY_PRESET hidden VISIBILITY_INLINES_HIDDEN ON)
if(MSVC)
    target_compile_definitions(_imgee PRIVATE _CRT_SECURE_NO_WARNINGS _USE_MATH_DEFINES NOMINMAX)
    target_compile_options(_imgee PRIVATE /bigobj /utf-8 /wd4297)      # 4297: IM_ASSERT throws in a destructor
    set_target_properties(_imgee PROPERTIES MSVC_RUNTIME_LIBRARY MultiThreadedDLL)   # /MD, as the bundle
else()
    target_compile_options(_imgee PRIVATE -fno-strict-aliasing -w)
endif()

install(TARGETS _imgee LIBRARY DESTINATION imgee)
