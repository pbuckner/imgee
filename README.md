# imgee

[ImGee](https://github.com/slgoldberg/ImGee) widgets for Python, drawing in
[imgui-bundle](https://github.com/pthom/imgui_bundle) windows.

```python
from imgui_bundle import imgui
import imgee

changed, gain = imgee.slider("Gain", gain, 0.0, 1.0, v_default=0.5)
```

Experimental: a minimal standalone build, to prove that it works on every platform. Not published.

## How it works

The extension module holds ImGee, its bindings, and a private copy of ImGui's C++ core. Every call adopts
imgui-bundle's current ImGui context, which it gets through nanobind's shared type registry. So a build works
with **one** imgui-bundle release, and these must match it:

| | set in |
|---|---|
| imgui-bundle release | `pyproject.toml` (`dependencies`), `CMakeLists.txt` (`IMGEE_BUNDLE_VERSION`) |
| ImGui commit | `CMakeLists.txt` (`IMGUI_COMMIT`) |
| nanobind internals version | `pyproject.toml` (`requires`) |
| ImGui configuration | `cpp/imgee_imgui_config.h` |
| compiler family | MSVC or clang-cl on Windows, not MinGW |

With any other release, `import imgee` raises `ImportError`.

## Build and test

    python3.12 -m pip wheel . --no-deps -w dist
    python3.12 -m pip install pytest dist/*.whl
    python3.12 -m pytest -v -rA

`.github/workflows/build.yml` builds and tests the release wheels, with cibuildwheel: Windows x64, Linux x64
(manylinux_2_28) and macOS arm64 (14 or later).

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
