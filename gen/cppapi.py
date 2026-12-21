"""Read ImGee's public C++ API with libclang.

The model is deliberately plain (dataclasses) so the classifier and emitters can be tested
without libclang. Requires the `libclang` wheel (pip install libclang) or the system
libclang (set LIBCLANG to its path).
"""
from __future__ import annotations

import glob
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))                # the py-imgee checkout
IMGEE = os.path.join(ROOT, "external", "ImGee")
IMGUI = os.path.join(ROOT, "external", "imgui")


def _portable(spelling: str) -> str:
    """size_t, which libclang's canonical types spell `unsigned long` (macOS, Linux): that is another type on
    64-bit Windows. (No public ImGee function takes a real `unsigned long`.)"""
    return re.sub(r"\bunsigned long\b(?! long)", "size_t", spelling)


def _canonical(t) -> str:
    return _portable(t.get_canonical().spelling)


@dataclass
class Param:
    name: str
    type: str              # as written (sugared), e.g. "const ImVec4 *"
    canonical: str         # desugared
    default: str | None    # source text after '=', or None


@dataclass
class Func:
    ns: str                # "ImGui", "ImGui::TimedTooltip", ...
    name: str
    header: str            # path relative to ImGee/, e.g. "widgets/imgui_knobs.h"
    line: int
    ret: str
    params: list[Param]
    variadic: bool = False
    forwards_to: str | None = None   # body is a single `return Other(...)`: "Ns::Other"
    forwards_same_params: bool = False  # ... and it passes its own parameters, in order
    ctype: str = ""        # canonical function type, e.g. "bool (const char *, float *)"
    is_template: bool = False

    @property
    def qualname(self) -> str:
        return f"{self.ns}::{self.name}"

    def cpp_signature(self) -> str:
        ps = ", ".join(f"{p.type} {p.name}" + (f" = {p.default}" if p.default else "") for p in self.params)
        return f"{self.ret} {self.name}({ps}{', ...' if self.variadic else ''})"


@dataclass
class Enum:
    ns: str
    name: str
    header: str
    line: int
    values: list[tuple[str, int]]
    scoped: bool = False       # enum class
    cpp_name: str = ""         # as code names it (qualified when in a namespace)


@dataclass
class Field:
    name: str
    type: str          # as written
    canonical: str
    is_array: bool = False
    is_function_pointer: bool = False


@dataclass
class Struct:
    ns: str
    name: str
    header: str
    line: int
    fields: list[Field]
    methods: list[str]
    cpp_name: str = ""
    default_constructible: bool = True


@dataclass
class Api:
    funcs: list[Func] = field(default_factory=list)
    enums: list[Enum] = field(default_factory=list)
    structs: list[Struct] = field(default_factory=list)
    version: str = ""


def _load_clang():
    import clang.cindex as ci
    lib = os.environ.get("LIBCLANG")
    if not lib and sys.platform == "darwin":
        for cand in ("/Library/Developer/CommandLineTools/usr/lib/libclang.dylib",
                     "/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/libclang.dylib"):
            if os.path.exists(cand):
                lib = cand
                break
    if lib and not ci.Config.loaded:
        ci.Config.set_library_file(lib)
    return ci


def _system_args() -> list[str]:
    if sys.platform != "darwin":
        return []
    sdk = subprocess.run(["xcrun", "--show-sdk-path"], capture_output=True, text=True).stdout.strip()
    args = ["-isysroot", sdk, "-isystem", f"{sdk}/usr/include/c++/v1"]
    return args


# The translation unit: what cpp/common.h compiles, without Python.
TU = """\
#include "imgui.h"
#include "imgui_internal.h"
#include "imgui193_compat.h"
#include "imgee.h"
#include "imgee_demo.h"
"""


def _read(path: str, cache: dict[str, bytes]) -> bytes:
    if path not in cache:
        with open(path, "rb") as fh:
            cache[path] = fh.read()
    return cache[path]


def parse() -> Api:
    if not os.path.exists(os.path.join(IMGEE, "imgee.h")):
        raise SystemExit("ImGee is missing: git submodule update --init")
    ci = _load_clang()
    args = ["-x", "c++", "-std=c++17", "-w", "-DNDEBUG", "-DIMGUI_BUNDLE_PYTHON_API",
            '-DIMGUI_USER_CONFIG="imgee_imgui_config.h"', "-DIMGEE_EXTERNAL_STB_IMAGE", "-DIMGEE_NO_IMGWINDOW_BRIDGE",
            f"-I{ROOT}/cpp", f"-I{IMGUI}", f"-I{IMGEE}"] + _system_args()
    tu = ci.Index.create().parse("imgee_api.cpp", args=args, unsaved_files=[("imgee_api.cpp", TU)])
    errors = [d for d in tu.diagnostics if d.severity >= ci.Diagnostic.Error]
    if errors:
        raise SystemExit("libclang could not parse ImGee:\n" + "\n".join(str(d) for d in errors[:20]))

    cache: dict[str, bytes] = {}
    api = Api()
    seen: set[tuple] = set()

    def text(ext) -> str:
        data = _read(ext.start.file.name, cache)
        return data[ext.start.offset:ext.end.offset].decode("utf8", "replace")

    def default_of(p) -> str | None:
        src = text(p.extent)
        depth = 0
        for i, ch in enumerate(src):      # first top-level '=' (not inside <...> or (...))
            if ch in "<([":
                depth += 1
            elif ch in ">)]":
                depth -= 1
            elif ch == "=" and depth == 0:
                return " ".join(src[i + 1:].split())
        return None

    def forwarding(c, params) -> tuple[str | None, bool]:
        body = [x for x in c.get_children() if x.kind == ci.CursorKind.COMPOUND_STMT]
        if not body:
            return None, False
        stmts = list(body[0].get_children())
        if len(stmts) != 1 or stmts[0].kind not in (ci.CursorKind.RETURN_STMT, ci.CursorKind.CALL_EXPR):
            return None, False
        for x in stmts[0].walk_preorder():
            if x.kind == ci.CursorKind.CALL_EXPR and x.referenced is not None and x.referenced.kind in (
                    ci.CursorKind.FUNCTION_DECL, ci.CursorKind.FUNCTION_TEMPLATE):
                r = x.referenced
                parent = r.semantic_parent.spelling if r.semantic_parent else ""
                passed = []
                for a in x.get_arguments():
                    refs = [y for y in a.walk_preorder() if y.kind == ci.CursorKind.DECL_REF_EXPR]
                    passed.append(refs[0].spelling if len(refs) == 1 else None)
                same = passed == [p.name for p in params]
                return f"{parent}::{r.spelling}", same
        return None, False

    def cppapi_default(a) -> bool:
        return default_of(a) is not None

    def walk(node, ns: list[str]):
        for c in node.get_children():
            f = c.location.file.name if c.location.file else ""
            in_imgee = f.startswith(IMGEE + "/") and "/tests/" not in f
            if c.kind == ci.CursorKind.NAMESPACE:
                if c.spelling != "std":
                    walk(c, ns + [c.spelling])
                continue
            if not in_imgee:
                continue
            header = os.path.relpath(f, IMGEE)
            nsname = "::".join(ns)
            key = (c.kind, nsname, c.spelling, c.type.spelling)
            if c.kind in (ci.CursorKind.FUNCTION_DECL, ci.CursorKind.FUNCTION_TEMPLATE):
                if key in seen:
                    # keep the definition (it has the body we inspect for forwarding)
                    if not c.is_definition():
                        continue
                    api.funcs[:] = [x for x in api.funcs if not (x.ns == nsname and x.name == c.spelling
                                                                  and x._typesig == c.type.spelling)]
                seen.add(key)
                params = [Param(p.spelling, p.type.spelling, _canonical(p.type), default_of(p))
                          for p in c.get_arguments()]
                fn = Func(nsname, c.spelling, header, c.location.line, c.result_type.spelling, params,
                          variadic=c.type.kind == ci.TypeKind.FUNCTIONPROTO and c.type.is_function_variadic())
                fn._typesig = c.type.spelling
                fn.ctype = _canonical(c.type)
                fn.is_template = c.kind == ci.CursorKind.FUNCTION_TEMPLATE
                fn.forwards_to, fn.forwards_same_params = forwarding(c, params)
                api.funcs.append(fn)
            elif c.kind == ci.CursorKind.ENUM_DECL and c.is_definition():
                api.enums.append(Enum(nsname, c.spelling, header, c.location.line,
                                      [(e.spelling, e.enum_value) for e in c.get_children()
                                       if e.kind == ci.CursorKind.ENUM_CONSTANT_DECL],
                                      scoped=c.is_scoped_enum(), cpp_name=c.type.get_canonical().spelling))
            elif c.kind in (ci.CursorKind.STRUCT_DECL, ci.CursorKind.CLASS_DECL) and c.is_definition():
                fields = []
                for x in c.get_children():
                    if x.kind != ci.CursorKind.FIELD_DECL:
                        continue
                    ct = x.type.get_canonical()
                    pointee = ct.get_pointee() if ct.kind == ci.TypeKind.POINTER else None
                    fields.append(Field(x.spelling, x.type.spelling, _portable(ct.spelling),
                                        is_array=ct.kind in (ci.TypeKind.CONSTANTARRAY, ci.TypeKind.INCOMPLETEARRAY),
                                        is_function_pointer=pointee is not None and pointee.kind in (
                                            ci.TypeKind.FUNCTIONPROTO, ci.TypeKind.FUNCTIONNOPROTO)))
                ctors = [x for x in c.get_children() if x.kind == ci.CursorKind.CONSTRUCTOR]
                api.structs.append(Struct(nsname, c.spelling, header, c.location.line, fields,
                                          [x.spelling for x in c.get_children() if x.kind == ci.CursorKind.CXX_METHOD],
                                          cpp_name=c.type.get_canonical().spelling,
                                          default_constructible=not ctors or any(
                                              len(list(k.get_arguments())) == 0 or all(
                                                  cppapi_default(a) for a in k.get_arguments()) for k in ctors)))

    walk(tu.cursor, [])
    import re
    m = re.search(r'#define\s+IMGEE_VERSION\s+"([^"]+)"', _read(os.path.join(IMGEE, "imgee.h"), cache).decode())
    api.version = m.group(1) if m else ""
    return api
