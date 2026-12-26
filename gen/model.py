"""The binding model for imgee's Python bindings for ImGee from its C++ headers.

(gen_imgee.py is the command line.)

Mapping rules (see API_REVIEW.md, "Rules"):
  * names: CamelCase -> snake_case, acronyms kept together (TextMDLink -> text_md_link);
  * pointer / reference outputs: value in, value out -- `changed, v = knob("x", v)`, as core imgui;
  * undo slots (v_last, last_item): two functions -- the plain name has no slot (ImGee remembers the restore
    value itself: C++ gets nullptr); name_ex takes it as its last argument, default None = the function's
    v_default / default_item (ImGee's "nothing to restore"), and always returns it last;
  * pure outputs (out_*, p_is_*): always returned;
  * a bool value (bool*) takes any object by its truth (bool | int), and is returned as a bool;
  * overloads that differ only in an equivalent type (color as ImVec4/ImU32, str/std::string,
    arrays/vectors, buffers/std::string*) are merged; float/int value overloads are split with
    `_int`; any other overload group needs a shape in policy.py.
"""
from __future__ import annotations

import collections
import os
import re
import sys
from dataclasses import dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cppapi  # noqa: E402
import policy  # noqa: E402

# ---- names ----------------------------------------------------------------------------------------

def snake(name: str) -> str:
    for word, repl in policy.RENAME_WORDS.items():
        name = name.replace(word, repl.capitalize())
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)     # URLParser -> URL_Parser
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)           # textMD -> text_MD
    return s.lower().strip("_")


def py_param_name(name: str) -> str:
    return snake(name.rstrip("_"))


def module_of(ns: str) -> str:
    """C++ namespace -> Python module path under imgee ('' is imgee itself)."""
    if ns in ("", "ImGui"):
        return ""
    parts = ns.split("::")
    assert parts[0] == "ImGui", ns
    return ".".join(snake(p) for p in parts[1:])


# ---- parameter mapping ----------------------------------------------------------------------------

@dataclass
class PyParam:
    name: str
    type: str           # Python type, for stubs and the review
    role: str           # in | inout | out | undo
    default: str | None # C++ default expression (source text), or None
    kind: str = ""      # how the C++ argument is made (see emit_cpp.py)
    cidx: int = -1      # index of the C++ parameter
    ctype: str = ""     # the C++ parameter's canonical type
    value: str = ""     # the C++ value type for inout / out / undo / scalars / enums / structs
    ref: str = ""       # undo_ex: the parameter whose value None stands for (v_default / default_item)


TRUTHY_RET = {"truthy": "bool", "opt_truthy": "bool | None"}   # what a truthy parameter returns
MACROS: dict[str, str] = {}     # object-like #defines used as defaults (IMGUI_EXTRA_*_CURSOR)
ENUMS: dict[str, str] = {}      # C++ enum type -> Python name (filled in main)
ENUM_CPP: dict[str, str] = {}   # C++ enum type (as spelled) -> canonical C++ name
STRUCTS: dict[str, str] = {}    # C++ struct type -> Python name
STRUCT_CPP: dict[str, str] = {} # C++ struct type (as spelled) -> canonical C++ name

SCALARS = {"float": "float", "double": "float", "int": "int", "unsigned int": "int", "short": "int",
           "bool": "bool", "size_t": "int", "ImU32": "int", "ImGuiID": "int", "unsigned long long": "int",
           "long long": "int", "unsigned long": "int", "long": "int"}


def _strip(t: str) -> str:
    return t.replace("const ", "").replace("&", "").replace("*", "").strip()


def map_param(f: cppapi.Func, i: int) -> PyParam | None | str:
    """A Python parameter, None to drop it (the emitter derives it), or why it cannot be mapped."""
    p = f.params[i]
    t = " ".join(p.type.split())
    ct = " ".join(p.canonical.split())
    nxt = f.params[i + 1] if i + 1 < len(f.params) else None
    prev = f.params[i - 1] if i > 0 else None
    nullable = p.default in ("nullptr", "NULL", "0") and "*" in t
    name = py_param_name(p.name)
    d = p.default

    def P(pytype, role, kind, value="", default=d):
        return PyParam(name, pytype, role, default, kind, i, ct, value)

    # counts / lengths that Python carries in the object itself (derived from the previous argument)
    if t in ("int", "size_t") and prev is not None and re.search(r"(count|len|size)$", p.name) and (
            "[]" in prev.type or "char *" in prev.type):
        return None
    if p.name == "text_end":
        return None
    # strings
    if t in ("const char *", "const char*"):
        # a default that is not a string literal (a macro) may be nullptr: the argument is optional
        if nullable or (d is not None and not d.strip().startswith('"')):
            return P("str | None", "in", "opt_cstr")
        return P("str", "in", "cstr")
    if t in ("const std::string &", "std::string"):
        return P("str", "in", "string")
    if t in ("const char *const[]", "const char *const *", "const char **"):
        return P("Sequence[str] | None", "in", "opt_cstrs") if nullable else P("Sequence[str]", "in", "cstrs")
    if t == "const std::vector<std::string> &":
        return P("Sequence[str]", "in", "strvec")
    if t == "const std::vector<std::string> *":
        return P("Sequence[str] | None", "in", "opt_strvec")
    if t == "char *" and nxt is not None and nxt.type == "size_t":
        if p.name.startswith("out_"):                   # write-only: returned, never passed
            return P("str", "out", "out_charbuf")
        return P("str", "inout", "charbuf")
    if t == "std::string *":
        if p.name.startswith("out_"):
            return P("str", "out", "out_strptr", "std::string")
        return P("str", "inout", "strptr", "std::string")
    # colors
    if t == "ImU32" and re.search(r"col", p.name):
        if d == "0":
            return P("Color | None", "in", "opt_u32color", default="nullptr")
        return P("Color", "in", "u32color")
    if t in ("const ImVec4 &", "ImVec4"):
        return P("Color", "in", "color")
    if t == "ImColor":
        return P("Color", "in", "imcolor")
    if t == "const ImVec4 *":
        return P("Color | None", "in", "opt_colorptr")
    # geometry
    if t in ("const ImVec2 &", "ImVec2"):
        if d is not None and re.search(policy.AUTO_SIZE, p.name) \
                and re.fullmatch(r"ImVec2\(0(\.0)?f?,0(\.0)?f?\)", d.replace(" ", "")):
            return P("ImVec2Like | None", "in", "opt_vec2", value=d, default="nullptr")   # None: ImGee decides
        return P("ImVec2Like", "in", "vec2")
    # value pointers / references
    m = re.fullmatch(r"(float|int|bool|double) ?([*&])", t)
    if m:
        pyt, val, ref = SCALARS[m.group(1)], m.group(1), m.group(2) == "&"
        if p.name in ("v_last", "last_item"):
            return P(pyt, "undo", "undo", val)
        if p.name.startswith("out_") or p.name.startswith("p_is_"):
            return P(pyt, "out", "out", val)
        if val == "bool" and not ref:        # a bool value takes any object, by its truth (user decision 2026-12-15)
            return P("bool | int | None", "inout", "opt_truthy", val) if nullable else P("bool | int", "inout", "truthy", val)
        if not ref and nullable:
            return P(pyt + " | None", "inout", "opt_inout", val)
        return P(pyt, "inout", "inout_ref" if ref else "inout", val)
    if t == "ImGuiID" and re.search(r"(^|_)id$", p.name):
        return P("ID", "in", "id", "ImGuiID")
    if t in SCALARS:
        return P(SCALARS[t], "in", "scalar", ct)
    base = _strip(t)
    if base.startswith("ImGui::"):
        base = base[len("ImGui::"):]
    if base in ENUMS and "*" not in t:
        return P(ENUMS[base], "in", "enum", ENUM_CPP[base])
    if re.fullmatch(r"ImGui\w*Flags|ImGuiMouseCursor_?|ImGuiKnobFlags|ImTextureID|ImGuiCol|ImGuiDir", base):
        return P("int", "in", "scalar", ct)
    if base in STRUCTS:
        if "*" in t:
            return P(STRUCTS[base] + (" | None" if nullable else ""), "in",
                     "opt_structptr" if nullable else "structptr", STRUCT_CPP[base])
        return P(STRUCTS[base], "in", "structref", STRUCT_CPP[base])
    if base.startswith("std::function<"):
        nargs = base.count("std::string")
        return P("Callable[[" + ", ".join(["str"] * nargs) + "], None]", "in", f"callable{nargs}")
    if base == "std::vector<DocumentTocEntry>" and "&" in t and not t.startswith("const"):
        return P("list[DocumentTocEntry]", "out", "out", "std::vector<ImGui::DocumentTocEntry>")
    if base in ("ImDrawList", "ImFont", "ImGuiStyle") and "*" in t:
        return P(base + " | None" if nullable else base, "in", "nbptr", base)
    return f"unmapped type {t}"


@dataclass
class PyForm:
    func: cppapi.Func
    params: list[PyParam]
    error: str | None = None

    def key(self) -> tuple:
        """What distinguishes this overload in Python (names, types and roles; not defaults)."""
        return tuple(("str | int" if (p.type == "ID" or (p.type == "str" and p.name.endswith("id")))
                      else p.type.replace(" | None", ""), p.role) for p in self.params)

    def looseness(self) -> int:
        """How much a caller may leave out: prefer this form's defaults when merging."""
        return sum((p.default is not None) + ("None" in p.type) for p in self.params)

    def signature(self, pyname: str) -> str:
        ins = []
        for p in self.params:
            if p.role in ("out", "omitted"):
                continue
            s = f"{p.name}: {p.type}"
            if p.role == "undo":
                s = f"{p.name}: {p.type} | None = None"
            elif p.default is not None:
                s += f" = {py_default(p)}"
            ins.append(s)
        outs = [p for p in self.params if p.role in ("inout", "out")]
        ret = py_return(self.func.ret)
        rets = ([ret] if ret != "None" else []) + [(TRUTHY_RET[p.kind] if p.kind in TRUTHY_RET else p.type.replace(" | None", "")
                                                    if p.kind == "undo_ex" else p.type) for p in outs]
        r = rets[0] if len(rets) == 1 else ("None" if not rets else f"tuple[{', '.join(rets)}]")
        undo = [p for p in self.params if p.role == "undo"]
        if undo:
            r += f"  (+ {undo[0].name} when passed)"
        return f"{pyname}({', '.join(ins)}) -> {r}"


def py_return(t: str) -> str:
    t = " ".join(t.split())
    if "<" not in t:                           # canonical types are qualified: ImGui::X::Y & -> Y
        t = re.sub(r"\b(?:\w+::)+(\w+)", r"\1", t).replace("&", "").replace("const ", "").strip()
    if t == "void":
        return "None"
    if t in SCALARS:
        return SCALARS[t]
    if t == "LinkClickResult":
        return "LinkClickResult"
    if t in ("ImVec2",):
        return "ImVec2"
    if t in ("std::string", "string", "const char *", "char *", "basic_string<char>"):
        return "str | None" if "*" in t else "str"
    base = _strip(t)
    if base in STRUCTS:
        return STRUCTS[base]
    if base in ENUMS:
        return ENUMS[base]
    if base == "ImFont":
        return "ImFont | None"
    if base.startswith("std::vector<"):
        inner = base[len("std::vector<"):-1]
        return f"list[{STRUCTS.get(inner, inner)}]"
    return t


def py_default(p: PyParam) -> str:
    d = p.default.replace(" ", "")
    if d in ("nullptr", "NULL"):
        return "None"
    if d in ("true", "false"):
        return d.capitalize()
    if re.fullmatch(r"-?[\d.]+f?", d):
        return d.rstrip("f") if "." in d else d
    m = re.fullmatch(r"ImVec2\((-?[\d.]+)f?,(-?[\d.]+)f?\)", d)
    if m:
        return f"({m.group(1)}, {m.group(2)})"
    m = re.fullmatch(r"ImVec4\((-?[\d.]+)f?,(-?[\d.]+)f?,(-?[\d.]+)f?,(-?[\d.]+)f?\)", d)
    if m:
        return "(" + ", ".join(m.groups()) + ")"
    if d.startswith('"'):
        return p.default
    if d == "(ImTextureID)0":
        return "0"
    for cname, pyname in ENUMS.items():
        prefix = cname.rstrip("_") + "_"
        if d.startswith(prefix):
            return f"{pyname}.{snake(d[len(prefix):])}"
    d = MACROS.get(d, d)
    m = re.fullmatch(r"ImGui(\w+?)_(\w+)", d)
    if m:
        return f"imgui.{m.group(1)}_.{snake(m.group(2))}"
    return d          # a C++ expression: resolved when generating


def py_form(f: cppapi.Func) -> PyForm:
    params: list[PyParam] = []
    for i in range(len(f.params)):
        r = map_param(f, i)
        if isinstance(r, str):
            return PyForm(f, params, error=f"{f.params[i].name}: {r}")
        if r is not None:
            params.append(r)
    if f.variadic:        # printf-style: Python formats; the last parameter (fmt) is the text
        if params and params[-1].name == "fmt":
            last = params[-1]
            params[-1] = PyParam("text", "str", "in", None, "printf", last.cidx, last.ctype)
    return PyForm(f, params)


# ---- classification -------------------------------------------------------------------------------

@dataclass
class Group:
    ns: str
    name: str
    header: str
    funcs: list[cppapi.Func]
    status: str = ""                 # bound | alias | int_split | shape | decide | excluded
    reason: str = ""
    forms: list[PyForm] | None = None
    alias_of: str | None = None
    dropped: list[tuple[str, str]] | None = None    # (C++ signature, why) merged or excluded overloads

    @property
    def qualname(self) -> str:
        return f"{self.ns}::{self.name}"

    @property
    def pyname(self) -> str:
        mod = module_of(self.ns)
        return (mod + "." if mod else "") + snake(self.name)


def excluded_ns(ns: str) -> str | None:
    """policy.EXCLUDE_NAMESPACES names a namespace anywhere ("Detail") or a qualified one ("ImGui::Markdown::TimedTooltip")."""
    parts = ns.split("::")
    for i, part in enumerate(parts):
        why = policy.EXCLUDE_NAMESPACES.get(part) or policy.EXCLUDE_NAMESPACES.get("::".join(parts[:i + 1]))
        if why:
            return why
    return None


def excluded_header(header: str) -> str | None:
    return policy.EXCLUDE_HEADERS.get(header)


INTISH = {"int"}


def int_float_split(forms: list[PyForm]) -> bool:
    if len(forms) != 2:
        return False
    a, b = forms
    if len(a.params) != len(b.params):
        return False
    diff = [(x, y) for x, y in zip(a.params, b.params) if (x.name, x.type, x.role) != (y.name, y.type, y.role)]
    return bool(diff) and all(x.name == y.name and x.role == y.role and {x.type, y.type} == {"float", "int"}
                              for x, y in diff) and any(x.role == "inout" for x, _ in diff)


def classify(api: cppapi.Api) -> list[Group]:
    groups: dict[tuple, Group] = collections.OrderedDict()
    for f in api.funcs:
        if not f.ns.startswith("ImGui") and f.ns != "ImGee":
            continue
        k = (f.ns, f.name)
        if k not in groups:
            groups[k] = Group(f.ns, f.name, f.header, [])
        groups[k].funcs.append(f)

    for g in groups.values():
        why = excluded_ns(g.ns) or excluded_header(g.header) or policy.EXCLUDE.get(g.qualname)
        if why:
            g.status, g.reason = "excluded", why
            continue
        if g.name.endswith("V") and any("va_list" in p.type for f in g.funcs for p in f.params):
            g.status, g.reason = "excluded", "va_list variant (Python formats its own strings)"
            continue
        dropped = []
        funcs = []
        for f in g.funcs:
            sig = f.cpp_signature()
            ex = [why for sub, why in policy.EXCLUDE_OVERLOADS.get(g.qualname, []) if sub in sig]
            if ex:
                dropped.append((sig, ex[0]))
            else:
                funcs.append(f)
        forms = [py_form(f) for f in funcs]
        bad = [x for x in forms if x.error]
        forms = [x for x in forms if not x.error]
        for x in bad:
            dropped.append((x.func.cpp_signature(), "cannot map: " + x.error))
        # printf-style forms are covered by a std::string form taking the same other parameters
        plain = [x for x in forms if not x.func.variadic]
        for x in [x for x in forms if x.func.variadic]:
            others = sorted((p.type.replace(" | None", ""), p.role) for p in x.params if p.name != "text")
            if any(sorted((q.type.replace(" | None", ""), q.role) for q in y.params
                          if q.type != "str" or q.role != "in" or "id" in q.name) == others for y in plain):
                dropped.append((x.func.cpp_signature(), "printf-style; the str form covers it"))
                forms.remove(x)
        # merge overloads whose Python form is identical; an id taken as str or ImGuiID becomes str | int
        for x in list(forms):
            if any(p.name == "items_separated_by_zeros" for p in x.params) and len(forms) > 1:
                dropped.append((x.func.cpp_signature(), "the list-of-items form covers it"))
                forms.remove(x)
        uniq: dict[tuple, PyForm] = {}
        for x in forms:
            k = x.key()
            if k in uniq:
                rank = lambda f: (any(p.type == "ID" for p in f.params), f.looseness())
                keep, drop = (x, uniq[k]) if rank(x) > rank(uniq[k]) else (uniq[k], x)
                uniq[k] = keep
                dropped.append((drop.func.cpp_signature(), "merged (equivalent Python types)"))
            else:
                uniq[k] = x
        g.forms = list(uniq.values())
        # a form that is another form minus trailing defaulted parameters adds nothing
        for x in list(g.forms):
            kx = x.key()
            for y in g.forms:
                ky = y.key()
                if y is not x and len(ky) > len(kx) and ky[:len(kx)] == kx and all(
                        p.default is not None or p.role in ("undo", "out") for p in y.params[len(kx):]):
                    dropped.append((x.func.cpp_signature(), "covered by an overload with more defaulted parameters"))
                    g.forms.remove(x)
                    break
        for x in g.forms:
            ids = [i for i, (t, _) in enumerate(x.key()) if t == "str | int"]
            same = [y for y in forms if y.key() == x.key()]
            for i in ids:
                if len({y.params[i].type for y in same}) > 1:
                    q = x.params[i]
                    x.params[i] = PyParam(q.name if q.type == "str" else "str_id", "str | int", q.role, q.default,
                                          "anyid_cstr" if q.kind in ("cstr", "string") else "anyid", q.cidx, q.ctype)
                elif x.params[i].type == "ID":
                    q = x.params[i]
                    x.params[i] = PyParam(q.name, "int", q.role, q.default, "scalar", q.cidx, q.ctype, "ImGuiID")
        g.dropped = dropped
        if not g.forms:
            g.status, g.reason = "excluded", "no overload can be mapped"
            continue
        targets = {f.forwards_to for f in funcs if f.forwards_same_params}
        if len(targets) == 1 and all(f.forwards_same_params for f in funcs):
            t = targets.pop()
            if t.split("::")[-1] != g.name and not excluded_ns(t.rsplit("::", 1)[0]):
                g.alias_of = t
        if len(g.forms) == 1:
            g.status = "bound"
        elif int_float_split(g.forms):
            g.status = "int_split"
        elif g.qualname in policy.SHAPES:
            g.status = "shape"
        else:
            g.status = "decide"
    return list(groups.values())


# ---- review document ------------------------------------------------------------------------------

RULES = """\
## Rules applied mechanically

* **Module**: flat, mirroring `ImGui::`: `imgee.knob()`. The C++ sub-namespaces become submodules:
  `ImGui::TimedTooltip::Text` -> `imgee.timed_tooltip.text`, `ImGui::Markdown::Text` -> `imgee.markdown.text`.
  Docs are split by the header each function comes from (shown in brackets below).
* **Names**: CamelCase -> snake_case, acronyms kept together: `TextMDLink` -> `text_md_link`,
  `OpenURL` -> `open_url`, `ShowImGeeDemoWindow` -> `show_imgee_demo_window`. Parameter names too
  (`imageName` -> `image_name`); argument order follows C++.
* **Aliases**: every C++ alias is bound under its own snake_case name.
* **Outputs**: `float* v`, `bool* open`, `int& v` -> value in, value back:
  `changed, v = imgee.slider_with_reset("Gain", v, 0.5, 0.0, 1.0)`. A function returning void returns
  just the value(s). Pure outputs (`out_*`, `p_is_*`) are always returned.
* **Undo slots** (`v_last`, `last_item`): optional keyword; when passed, its new value is returned last.
* **Strings**: `const char*` / `std::string` -> `str`; `text_end` / lengths dropped;
  item arrays + counts / `std::vector<std::string>` -> any sequence of `str`;
  `char* buf, size_t` and `std::string*` -> `str` in, `str` back.
* **printf-style** (`fmt, ...`): take one `text: str` (format it in Python, e.g. with an f-string).
* **Colors**: `ImVec4`, `ImU32`, `ImColor` overloads merge into one `Color` parameter accepting an
  `ImVec4`, an `(r, g, b[, a])` tuple, or a packed int (`imgui.get_color_u32()`, `xp.makeColor()`).
* **float / int** value overloads -> two names, `_int` after the widget noun:
  `slider_with_reset` / `slider_int_with_reset`.
* **`LinkClickResult`** is returned as is (user decision 2026-12-17): truth-testing it (`if`, `bool()`) marks
  the click handled, as C++'s `if (ButtonLink(...))` does; never tested, a click toggles a following timed tooltip.
* **Enums**: `enum.IntFlag` named as core imgui does (`ImGui` prefix dropped, `Im` kept), members
  snake_case without the prefix: `ImGuiKnobFlags_ShowTicks` -> `KnobFlags_.show_ticks`.
  **Flags typedefs** (`ImGuiSliderFlags`, ...) and `ImGuiMouseCursor` are `int`, as in core imgui.
* **Structs**: bound as classes with snake_case fields; C++ function-pointer fields are not exposed.
"""


def write_review(api: cppapi.Api, groups: list[Group], path: str) -> None:
    by_status = collections.Counter(g.status for g in groups)
    out = [f"# ImGee {api.version}: Python binding review\n",
           "GENERATED by `gen/gen_imgee.py review` from the ImGee headers. "
           "Decisions live in `policy.py`; this file shows their effect.\n",
           f"* functions bound: **{by_status['bound'] + by_status['int_split'] + by_status['shape']}** "
           f"(+ {sum(1 for g in groups if g.alias_of and g.status != 'excluded')} of them aliases)",
           f"* float/int pairs split: **{by_status['int_split']}**",
           f"* overload groups with a proposed shape: **{by_status['shape']}**",
           f"* **needing a decision: {by_status['decide']}**",
           f"* excluded: {by_status['excluded']}\n",
           RULES]

    out.append("## Needs a decision: overloads that mean different things\n")
    out.append("Each group lists the C++ overloads and the Python form each maps to. "
               "A proposal goes in `policy.SHAPES`.\n")
    for g in groups:
        if g.status not in ("decide", "shape"):
            continue
        out.append(f"### `{g.qualname}` [{g.header}]\n")
        if g.alias_of:
            out.append(f"Alias of `{g.alias_of}`: takes whatever shape that gets.\n")
        out.append("```")
        for x in g.forms:
            out.append(f"// {x.func.cpp_signature()}")
            out.append(f"   {x.signature(g.pyname)}")
        out.append("```")
        if g.status == "shape":
            sig, note = policy.SHAPES[g.qualname]
            out.append(f"**Proposed:**\n```python\n{sig}\n```\n{note}\n")
        else:
            out.append("**NO PROPOSAL YET**\n")

    out.append("## Bound\n")
    by_header = collections.defaultdict(list)
    for g in groups:
        if g.status in ("bound", "int_split"):
            by_header[g.header].append(g)
    for header in sorted(by_header):
        out.append(f"### {header}\n")
        out.append("```")
        for g in by_header[header]:
            fix = (lambda x: _param_fix(g, policy.PARAMS[g.qualname], x)) if g.qualname in policy.PARAMS else (lambda x: x)
            pyname = (g.pyname.rsplit(".", 1)[0] + "." if "." in g.pyname else "") + policy.PARAMS[g.qualname]["name"] \
                if "name" in policy.PARAMS.get(g.qualname, {}) else g.pyname
            if g.status == "int_split":
                fl = next(x for x in g.forms if any(p.type == "float" and p.role == "inout" for p in x.params))
                it = next(x for x in g.forms if x is not fl)
                out.append(fix(fl).signature(g.pyname) + ("    # policy.PARAMS" if g.qualname in policy.PARAMS else ""))
                out.append(fix(it).signature(int_name(g.pyname)))
            else:
                out.append(fix(g.forms[0]).signature(pyname) + (f"    # alias of {g.alias_of}" if g.alias_of else ""))
        out.append("```\n")

    out.append("## Excluded\n")
    out.append("| C++ | why |\n|---|---|")
    for g in groups:
        if g.status == "excluded" and not excluded_ns(g.ns) and not excluded_header(g.header):
            out.append(f"| `{g.qualname}` | {g.reason} |")
    hidden = collections.Counter(excluded_ns(g.ns) for g in groups if g.status == "excluded" and excluded_ns(g.ns))
    out.append("\nWhole namespaces: " + ", ".join(f"`{ns}` ({why})" for ns, why in policy.EXCLUDE_NAMESPACES.items()) + ".\n")
    out.append("Whole headers: " + ", ".join(f"`{h}` ({why})" for h, why in policy.EXCLUDE_HEADERS.items()) + ".\n")

    out.append("## Overloads merged or dropped\n")
    out.append("```")
    for g in groups:
        for sig, why in (g.dropped or []):
            out.append(f"{g.qualname}: {why}\n    {sig}")
    out.append("```\n")

    out.append("## Types\n")
    out.append("| C++ | Python | header |\n|---|---|---|")
    for e in api.enums:
        if excluded_ns(e.ns) or not e.name:
            continue
        out.append(f"| enum `{e.ns + '::' if e.ns else ''}{e.name}` | `{enum_pyname(e)}` | {e.header} |")
    for s in api.structs:
        if excluded_ns(s.ns):
            continue
        out.append(f"| struct `{s.ns}::{s.name}` ({len(s.fields)} fields) | `{s.name}` | {s.header} |")
    out.append("")

    with open(path, "w") as fh:
        fh.write("\n".join(out))


def int_name(pyname: str) -> str:
    for noun in ("slider", "drag", "combo", "knob", "toggle_button"):
        if f"{noun}" in pyname:
            return pyname.replace(noun, noun + "_int", 1)
    return pyname + "_int"


def enum_pyname(e: cppapi.Enum) -> str:
    n = e.name
    if n.startswith("ImGui"):
        n = n[len("ImGui"):]
    return n


def load() -> tuple[cppapi.Api, list[Group]]:
    """Parse ImGee and classify every function: the input of the review and the emitters."""
    api = cppapi.parse()
    api.enums[:] = [e for e in api.enums if not excluded_header(e.header)
                    and f"{e.ns}::{e.name}" not in policy.EXCLUDE_ENUMS]
    api.structs[:] = [s for s in api.structs if not excluded_header(s.header)]
    for e in api.enums:
        if e.name and not excluded_ns(e.ns):
            for n in (e.name, e.name.rstrip("_")):
                ENUMS[n] = enum_pyname(e)
                ENUM_CPP[n] = e.cpp_name
    for s in api.structs:
        if not excluded_ns(s.ns):
            py = policy.STRUCT_NAMES.get(s.name, s.name)
            for n in (s.name, f"{s.ns.split('::')[-1]}::{s.name}"):
                STRUCTS[n] = py
                STRUCT_CPP[n] = s.cpp_name
            s.name = py                              # (the C++ type stays s.cpp_name)
    for h in cppapi.glob.glob(os.path.join(cppapi.IMGEE, "**", "*.h"), recursive=True):
        for m in re.finditer(r"^#define\s+(IMGUI_EXTRA_\w+)\s+(ImGui\w+)\s*$", open(h).read(), re.M):
            MACROS[m.group(1)] = m.group(2)
    return api, classify(api)


# ---- the final list of Python functions -----------------------------------------------------------

@dataclass
class Entry:
    """One Python function (perhaps with overloads) in one module."""
    module: str                 # "" for imgee itself, "timed_tooltip", "markdown.timed_tooltip", ...
    name: str                   # Python name
    forms: list[PyForm]         # one per overload, in dispatch order
    group: Group
    no_context: bool = False
    retain: tuple = ()          # parameter names whose strings are interned
    merge: tuple | None = None  # policy.MERGE: (the plain C++ form, the parameter whose None selects it)


def _shape_forms(g: Group, impl: dict) -> list[tuple[str, list[PyForm]]]:
    """(python name, forms) for a SHAPES group."""
    def tweak(x: PyForm) -> PyForm:
        params = []
        for p in x.params:
            q = PyParam(**p.__dict__)
            if q.name in impl.get("defaults", {}):
                q.default = impl["defaults"][q.name]
                if q.default == "nullptr" and "None" not in q.type:
                    q.type += " | None"
                    q.kind = {"colorptr": "opt_colorptr", "cstr": "opt_cstr"}.get(q.kind, q.kind)
            if q.name in impl.get("truthy", []):
                if q.kind not in ("inout", "truthy") or q.value != "bool":
                    raise SystemExit(f"policy.SHAPE_IMPL[{g.qualname!r}]: truthy {q.name!r} is not a bool*")
                q.type, q.kind = "bool | int", "truthy"
            if q.name in impl.get("anyid", []):
                q.type, q.kind = "str | int", "anyid"
            if q.name in impl.get("rename", {}):
                q.name = impl["rename"][q.name]
            params.append(q)
        order = impl.get("order") if impl["mode"] == "pick" else None
        if order:
            rn = impl.get("rename", {})
            names = [rn.get(n, n) for n in order]
            params.sort(key=lambda q: names.index(q.name) if q.name in names else len(names))
        return PyForm(x.func, params)

    if impl["mode"] == "overloads":
        forms = [x for x in g.forms if not any(re.search(r, x.func.cpp_signature()) for r in impl.get("drop", []))]
        prio = impl.get("order", [])
        def rank(x):
            for i, r in enumerate(prio):
                if re.search(r, x.func.cpp_signature()):
                    return i
            return len(prio)
        forms.sort(key=rank)
        return [(snake(g.name), [tweak(x) for x in forms])]
    if impl["mode"] == "pick":
        out = []
        for pyname, regex, *opts in impl["forms"]:
            hits = [f for f in g.funcs if re.search(regex, f.cpp_signature())]
            if len(hits) != 1:
                raise SystemExit(f"policy.SHAPE_IMPL[{g.qualname!r}]: {regex!r} matches {len(hits)} overloads")
            form = py_form(hits[0])
            if form.error:
                raise SystemExit(f"{g.qualname}: {form.error}")
            if hits[0].variadic and form.params and form.params[-1].name == "fmt":
                last = form.params[-1]
                form.params[-1] = PyParam("text", "str", "in", None, "printf", last.cidx, last.ctype)
            form = tweak(form)
            for name in (opts[0] if opts else {}).get("omit", []):    # an output not returned: C++ gets nullptr
                hit = [p for p in form.params if p.name == name]
                if len(hit) != 1 or hit[0].role != "out" or "*" not in hit[0].ctype:
                    raise SystemExit(f"policy.SHAPE_IMPL[{g.qualname!r}]: omit {name!r} is not a pointer output")
                hit[0].role, hit[0].kind = "omitted", "omitted"
            out.append((pyname, [form]))
        return out
    raise SystemExit(f"policy.SHAPE_IMPL[{g.qualname!r}]: unknown mode {impl['mode']!r}")


def _param_fix(g: Group, impl: dict, x: PyForm) -> PyForm:
    """policy.PARAMS: rename parameters, drop C++ defaults."""
    rn, req, order = impl.get("rename", {}), impl.get("required", []), impl.get("order", [])
    names = [p.name for p in x.params]
    for n in list(rn) + list(req):
        if n not in names:
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: no parameter {n!r} in {x.func.cpp_signature()}")
    params = []
    for p in x.params:
        q = PyParam(**p.__dict__)
        if q.name in req:
            q.default = None
        q.name = rn.get(q.name, q.name)
        params.append(q)
    if order:       # Python names (after renaming), first, in this order; the others follow in C++ order
        missing = [n for n in order if n not in [q.name for q in params]]
        if missing:
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: order names unknown parameters {missing}")
        params.sort(key=lambda q: order.index(q.name) if q.name in order else len(order))
    for cname, sep in impl.get("join", {}).items():    # a str parameter which also takes a sequence of str
        q = next((q for q in params if q.name == rn.get(cname, cname)), None)
        if q is None or q.kind not in ("cstr", "opt_cstr"):
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: join names {cname!r}, not a const char* parameter")
        q.kind, q.ref = "joined_str", sep
        q.type = "str | Sequence[str]" + (" | None" if (q.default or "").strip() in ("nullptr", "NULL") else "")
    for cname, enum in impl.get("none", {}).items():   # a C++ sentinel default shown as None, typed as an enum
        q = next((q for q in params if q.name == rn.get(cname, cname)), None)   # (or as float / int: FLT_MAX, -1)
        if q is None or q.default is None:
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: none names {cname!r}, not a parameter with a default")
        if enum not in ENUMS and enum not in ("float", "int"):
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: none: unknown enum {enum!r}")
        q.kind, q.ref, q.value = "opt_sentinel", q.default, enum        # ref: the C++ sentinel (passed for None)
        q.type, q.default = ENUMS.get(enum, enum) + " | None", "nullptr"
    gate = impl.get("gate")
    if gate:        # a C++ bool hidden from Python: on when the gate parameter is not None (see policy.PARAMS)
        by = {q.name: q for q in params}
        for n in (gate["param"], gate["flag"], gate["below"]):
            if n not in by:
                raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: gate names unknown parameter {n!r}")
        flag, val = by[gate["flag"]], by[gate["param"]]
        if flag.kind != "scalar" or flag.value != "bool":
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: gate flag {flag.name!r} is not a bool")
        flag.role, flag.kind, flag.ref = "omitted", "gate_flag", val.name
        val.kind, val.ref, val.type = "opt_gate", gate["below"], val.type + " | None"
        if "default" in gate:
            val.default = gate["default"]
    seen_default = False
    for q in params:
        if q.role not in ("in", "inout"):
            continue
        if q.default is not None:
            seen_default = True
        elif seen_default:
            raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: required {q.name!r} follows a defaulted parameter")
    return PyForm(x.func, params)


def entries(groups: list[Group]) -> list[Entry]:
    out = []
    for g in groups:
        if g.status == "excluded" or g.qualname in policy.HAND:
            continue
        mod = module_of(g.ns)
        if g.status == "bound":
            named = [(snake(g.name), g.forms)]
        elif g.status == "int_split":
            fl = next(x for x in g.forms if any(p.type == "float" and p.role == "inout" for p in x.params))
            it = next(x for x in g.forms if x is not fl)
            named = [(snake(g.name), [fl]), (int_name(snake(g.name)), [it])]
        elif g.status == "shape":
            impl = policy.SHAPE_IMPL.get(g.qualname)
            if impl is None:
                raise SystemExit(f"{g.qualname}: in policy.SHAPES but not policy.SHAPE_IMPL")
            if impl["mode"] == "hand":
                continue
            named = _shape_forms(g, impl)
            if impl["mode"] == "overloads" and "name" in impl:      # renamed (all overloads keep one name)
                named = [(impl["name"], fs) for _, fs in named]
        else:
            raise SystemExit(f"{g.qualname}: needs a decision (policy.SHAPES) -- run `gen_imgee.py review`")
        if g.qualname in policy.PARAMS:
            if g.status not in ("bound", "int_split"):
                raise SystemExit(f"policy.PARAMS[{g.qualname!r}]: only for plain functions (use SHAPE_IMPL)")
            pp = policy.PARAMS[g.qualname]
            named = [(pp.get("name", n), [_param_fix(g, pp, x) for x in fs]) for n, fs in named]
        noctx = any(re.search(r, g.qualname) for r in policy.NO_CONTEXT)
        retain = tuple(policy.RETAIN_STRINGS.get(g.qualname, ()))
        for name, forms in named:
            for x in forms:
                for p in x.params:
                    if p.kind == "anyid_cstr":
                        raise SystemExit(f"{g.qualname}: a str | int id implemented by the str overload")
            out += undo_split(Entry(mod, name, forms, g, noctx, retain))
    return out + merged_entries(groups)


UNDO_DEFAULTS = ("v_default", "default_item")      # what an undo slot's None means, by parameter name


def merged_entries(groups: list[Group]) -> list[Entry]:
    """policy.MERGE: one Python function per plain control + its "with reset" twin (see policy.py)."""
    by_q = {g.qualname: g for g in groups}

    def form_of(q, regex, name):
        g = by_q.get(q)
        if g is None:
            raise SystemExit(f"policy.MERGE[{name!r}]: no C++ function {q}")
        hits = [f for f in g.funcs if re.search(regex, f.cpp_signature())]
        if not hits:
            raise SystemExit(f"policy.MERGE[{name!r}]: {regex!r} matches no overload of {q}")
        x = py_form(hits[0])
        if x.error:
            raise SystemExit(f"policy.MERGE[{name!r}]: {q}: {x.error}")
        return x, g

    out = []
    for name, (pq, prx, rq, rrx, after) in policy.MERGE.items():
        plain, _ = form_of(pq, prx, name)
        reset, g = form_of(rq, rrx, name)
        pnames = {p.name: p for p in plain.params}
        ps = [PyParam(**p.__dict__) for p in reset.params]
        ref = next((p for p in ps if p.name in UNDO_DEFAULTS), None)
        if ref is None or after not in [p.name for p in ps]:
            raise SystemExit(f"policy.MERGE[{name!r}]: no {' / '.join(UNDO_DEFAULTS)} or {after!r} in {rq}")
        missing = set(pnames) - {p.name for p in ps}
        if missing:
            raise SystemExit(f"policy.MERGE[{name!r}]: {pq} has parameters {rq} lacks: {sorted(missing)}")
        for p in ps:
            if p.role == "undo":
                p.role, p.kind = "omitted", "omitted"
            elif p.name in pnames and pnames[p.name].default is not None:
                p.default = pnames[p.name].default          # the plain control's defaults (e.g. knob's v_min / v_max)
        ps.remove(ref)
        ref.kind, ref.default, ref.type = "merge_default", "nullptr", ref.type + " | None"
        ps.insert([p.name for p in ps].index(after) + 1, ref)
        rn = {**policy.PARAMS.get(pq, {}).get("rename", {}), **policy.PARAMS.get(rq, {}).get("rename", {})}
        if rn:      # both halves: the merged call passes the plain control the same a_<name> arguments
            for q in ps + [p for p in plain.params]:
                q.name = rn.get(q.name, q.name)
        out.append(Entry(module_of(g.ns), name, [PyForm(reset.func, ps)], g,
                         any(re.search(r, g.qualname) for r in policy.NO_CONTEXT), (), (plain, ref.name)))
    return out


def undo_split(e: Entry) -> list[Entry]:
    """An entry with an undo slot -> the plain function (no slot: C++ gets nullptr) and name_ex (the slot as its
    last argument, None = the default parameter's value, and always returned last). Others: unchanged."""
    if not any(p.role == "undo" for x in e.forms for p in x.params):
        return [e]
    plain, ex = [], []
    for x in e.forms:
        ps = [PyParam(**p.__dict__) for p in x.params]
        for p in ps:
            if p.role == "undo":
                p.role, p.kind = "omitted", "omitted"
        plain.append(PyForm(x.func, ps))
        if any(p.role == "undo" for p in x.params):
            names = {p.name for p in x.params}
            ref = next((n for n in UNDO_DEFAULTS if n in names), None)
            if ref is None:
                raise SystemExit(f"{e.group.qualname}: undo slot without a {' / '.join(UNDO_DEFAULTS)} parameter")
            ps = [PyParam(**p.__dict__) for p in x.params]
            for p in ps:
                if p.role == "undo":
                    p.role, p.kind, p.ref, p.default = "inout", "undo_ex", ref, "nullptr"
                    p.type = p.type.replace(" | None", "") + " | None"
            ex.append(PyForm(x.func, ps))
    return [Entry(e.module, e.name, plain, e.group, e.no_context, e.retain),
            Entry(e.module, e.name + "_ex", ex, e.group, e.no_context, e.retain)]
