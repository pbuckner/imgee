#!/bin/bash
# Build the live Markdown page: web/build.sh OUT_DIR
#   em++ (Emscripten, https://emscripten.org) must be on the PATH, and the submodules checked out.
#   web/examples.json is GENERATED: gen/docs/markdown_examples.py --json web/examples.json
# The result is static files (index.html, .js, .wasm, .data, examples.json): serve them over HTTP.
set -euo pipefail
[ $# -eq 1 ] || { sed -n '2,5p' "$0"; exit 1; }
mkdir -p "$1"
OUT="$(cd "$1" && pwd)"
cd "$(dirname "$0")/.."
OBJ="$(mktemp -d)"
trap 'rm -rf "$OBJ"' EXIT
FLAGS=(-std=c++17 -Os -sUSE_SDL=2 '-DIMGUI_USER_CONFIG="imgui_config.h"' -Iweb -Iexternal/imgui -Iexternal/imgui/backends
       -Iexternal/ImGee)
IMGUI=external/imgui
em++ "${FLAGS[@]}" -c $IMGUI/imgui.cpp -o "$OBJ/imgui.o"             # (first, alone: it may have to build SDL2)
PIDS=()
for src in $IMGUI/imgui_{draw,tables,widgets,stacklayout}.cpp $IMGUI/backends/imgui_impl_{sdl2,opengl3}.cpp web/main.cpp; do
    em++ "${FLAGS[@]}" -c "$src" -o "$OBJ/$(basename "$src" .cpp).o" &
    PIDS+=($!)
done
for pid in "${PIDS[@]}"; do wait "$pid"; done                        # (stops here if one failed)
PRELOAD=()
for f in Roboto-Regular Roboto-Bold Roboto-Italic Roboto-BoldItalic RobotoMono-Regular; do
    PRELOAD+=(--preload-file "src/imgee/fonts/$f.ttf@/fonts/$f.ttf")
done
em++ -Os "$OBJ"/*.o -sUSE_SDL=2 -sMIN_WEBGL_VERSION=2 -sMAX_WEBGL_VERSION=2 -sALLOW_MEMORY_GROWTH=1 \
    -sEXPORTED_RUNTIME_METHODS=ccall --shell-file web/shell.html "${PRELOAD[@]}" -o "$OUT/index.html"
cp web/examples.json "$OUT/"
for f in external/ImGee/LICENSE external/imgui/LICENSE.txt src/imgee/fonts/LICENSE-*.txt; do
    printf '==== %s\n\n' "$f"; cat "$f"; printf '\n\n'
done > "$OUT/licenses.txt"
ls -l "$OUT"
