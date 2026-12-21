# imgee

Python bindings for [ImGee](https://github.com/slgoldberg/ImGee), Steven L. Goldberg's collection of
[Dear ImGui](https://github.com/ocornut/imgui) widgets and extensions: rotary knobs, toggle switches,
mouse-wheel sliders with reset, badges and pills, timed tooltips, Markdown, a document viewer, themes and more.
It draws in [imgui-bundle](https://github.com/pthom/imgui_bundle) windows.

```
pip install imgee
```
```python
from imgui_bundle import imgui, immapp
import imgee

gain = 0.5

def gui():
    global gain
    _, gain = imgee.knob("Gain", gain, 0.0, 1.0, v_default=0.5)   # double-click to reset
    imgee.markdown.text("**Bold**, *italic* and `code`")

immapp.run(gui, window_title="imgee")
```

## About this package

This is not an official ImGee release. It is published by Peter Buckner, as part of
[XPPython3](https://xppython3.rtfd.io) (Python plugins for the X-Plane flight simulator), with Steven Goldberg's
permission. Report problems with the Python package at https://github.com/pbuckner/py-imgee/issues, and
problems with the widgets themselves at https://github.com/slgoldberg/ImGee.

Function names follow Python conventions (`ImGui::Knob` is `imgee.knob`) using snake_case, and value widgets return
`(changed, value)`, as imgui-bundle's widgets do. See the [API documentation](https://xppython3.readthedocs.io/en/latest/development/modules/imgee.html).

## Requirements

* Python 3.12
* imgui-bundle **1.93.101** exactly. pip installs it. Each imgee release is built for one imgui-bundle release,
  and will not load with another.
* Windows x64; Linux x64 (glibc 2.28 or later); macOS 14 or later on Apple Silicon.
  On Windows, the Microsoft Visual C++ Redistributable, which imgui-bundle needs too.

## Versions

This imgee's version matches the C++ ImGee version it contains, plus a build number: these imgee python bindings
v1.7.1.0 are the first build of C++ ImGee 1.7.1. A rebuild of the same ImGee -- for example for a new imgui-bundle,
or a fix in these bindings -- is 1.7.1.1, 1.7.1.2 and so on. When the build is for a new version of ImGee, the first
three digits will update to match ImGee release.

## How it works

The python module holds ImGee, its bindings, and a private copy of ImGui's C++ core. Every call adopts
imgui-bundle's current ImGui context, which it gets through nanobind's shared type registry. So a build works
with **one** imgui-bundle release, and these must match it:

| | set in |
|---|---|
| imgui-bundle release | `pyproject.toml` (`dependencies`), `CMakeLists.txt` (`IMGEE_BUNDLE_VERSION`) |
| ImGui commit | the `external/imgui` submodule |
| nanobind internals version | `pyproject.toml` (`requires`) |
| ImGui configuration | `cpp/imgee_imgui_config.h` |
| compiler family | MSVC or clang-cl on Windows, not MinGW |

With any other release, `import imgee` raises `ImportError`.

## Build and test

Clone with the submodules (`external/ImGee`, `external/imgui`): `git clone --recursive`, or afterwards
`git submodule update --init`.

    python3.12 -m pip wheel . --no-deps -w dist
    python3.12 -m pip install pytest dist/*.whl
    python3.12 -m pytest -v -rA

`.github/workflows/build.yml` builds and tests the release wheels, with cibuildwheel: Windows x64, Linux x64
(manylinux_2_28) and macOS arm64 (14 or later).

## Updating the bindings

`gen/gen_imgee.py` generates `cpp/generated_imgee.cpp` and the stubs in `src/imgee/` from ImGee's headers
(`external/ImGee`). Every decision about the Python API is in `gen/policy.py`; `cpp/hand.cpp` has the functions bound
by hand. For a new ImGee: move the submodule to its release tag, then

    python3 -m venv /tmp/imgee-gen && /tmp/imgee-gen/bin/pip install libclang
    cd gen && /tmp/imgee-gen/bin/python gen_imgee.py review     # API_REVIEW.md: anything new that needs a decision
    /tmp/imgee-gen/bin/python gen_imgee.py generate             # C++ and stubs

then build and test (above), and run `gen/tools/stub_check.py` and `gen/tools/smoke_test.py` with that wheel
installed. The documentation is XPPython3's; `IMGEE_DOCS_DIR=<XPPython3>/docs/source/development/modules
python3 gen/docs/check.py` checks it against the stubs.

## Licences

This package is MIT (`LICENSE`). Its wheels also contain, under their own licences (in `licenses/` and the fonts'
folder):

| | licence |
|---|---|
| [ImGee](https://github.com/slgoldberg/ImGee), by Steven L. Goldberg: the widgets | BSD-3-Clause |
| [imgui_markdown](https://github.com/juliettef/imgui_markdown) (in ImGee, modified) | Zlib |
| [Dear ImGui](https://github.com/ocornut/imgui) ([imgui-bundle's version](https://github.com/pthom/imgui)), and its Proggy fonts | MIT |
| [stb](https://github.com/nothings/stb) (in ImGee and Dear ImGui) | MIT |
| [nanobind](https://github.com/wjakob/nanobind) | BSD-3-Clause |
| [robin-map](https://github.com/Tessil/robin-map) (in nanobind) | MIT |
| Roboto Regular, Medium, Light, Roboto Mono | OFL-1.1 |
| Roboto Bold, Italic, Bold Italic | Apache-2.0 |
