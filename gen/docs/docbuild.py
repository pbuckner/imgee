"""Starter entries for the imgee docs -- the pages are the master (see check.py).

    python3 docbuild.py --entry NAME [NAME ...]     print an entry for each (functions, classes, enums), to paste

The pages (docs/source/development/modules/imgee*.rst) are hand-maintained; check.py checks them against the API.
For a new function, class or enum (e.g. after an ImGee update), this prints a starting point: the signature(s),
typed :param lines and :return: from the generator's model, and the one-line descriptions in docdesc.py (TODO
where there is none). Dotted names are under imgee: "timed_tooltip.text". Hand-bound functions (hand.cpp,
imgee/__init__.py) are not in the model: write those by hand.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))          # the generator (gen/)
sys.path.insert(0, HERE)
import emit_cpp  # noqa: E402
import emit_pyi  # noqa: E402
import model as M  # noqa: E402
import docdesc as D  # noqa: E402


api, groups = M.load()
ents = M.entries(groups)
emit_cpp.write(api, ents, "/dev/null")
BY = {((e.module + ".") if e.module else "") + e.name: e for e in ents}
ALIASES = {}       # primary python name -> [alias python names]
for name, e in BY.items():
    if e.group.alias_of:
        tgt = e.group.alias_of if e.group.alias_of.startswith("ImGui") else "ImGui::" + e.group.alias_of
        prim = [n for n, x in BY.items() if x.group.qualname == tgt and not x.group.alias_of
                and (("_int" in n.rsplit(".", 1)[-1]) == ("_int" in name.rsplit(".", 1)[-1]))
                and (n.endswith("_ex") == name.endswith("_ex"))]
        if prim:
            ALIASES.setdefault(prim[0], []).append(name)
ALIAS_NAMES = {a for al in ALIASES.values() for a in al}


def short_type(t):
    t = t.replace("ID", "int").replace("Sequence[str]", "list[str]").replace("ImVec2Like", "ImVec2")
    return t.replace("ImGuiStyle", "Style")


def default_text(p):
    if p.role == "undo":
        return "None"
    d = emit_pyi.render_default(p)
    return d if d != "..." else D.DEFAULTS.get(p.default.strip(), p.default.strip())


def returns(x, undo):
    ret = M.py_return(emit_cpp.split_fn_type(x.func.ctype)[0])
    rets = ([ret] if ret != "None" else []) + [(M.TRUTHY_RET[p.kind] if p.kind in M.TRUTHY_RET else
                                                  short_type(p.type).replace(" | None", "") if p.kind == "undo_ex" else
                                                  short_type(p.type)) for p in x.params
                                                 if p.role in ("inout", "out")]
    if undo:
        rets += [p.type for p in x.params if p.role == "undo"]
    if not rets:
        return "None"
    return rets[0] if len(rets) == 1 else "tuple[" + ", ".join(rets) + "]"


def ret_names(pyname, x, undo):
    """[(name, type)] of what the call returns: the C++ result, then each inout / out parameter (then the undo slot).
    Names: docdesc.RNAMES[pyname] overrides; else changed (a bool result beside values) / result, and the
    parameter's name (v, p_value, val_ref: value; out_x: x; p_is_x: is_x)."""
    ret = M.py_return(emit_cpp.split_fn_type(x.func.ctype)[0])
    vals = [p for p in x.params if p.role in ("inout", "out")] + ([p for p in x.params if p.role == "undo"] if undo else [])
    out = []
    if ret != "None":
        out.append(("changed" if ret == "bool" and any(p.role == "inout" for p in vals) else "result", ret))
    for p in vals:
        n = p.name
        n = "value" if n in ("v", "p_value", "val_ref") else n
        n = n[len("out_"):] if n.startswith("out_") else ("is_" + n[len("p_is_"):] if n.startswith("p_is_") else n)
        n = n[len("p_"):] if n.startswith("p_") else n
        out.append((n, M.TRUTHY_RET[p.kind] if p.kind in M.TRUTHY_RET else
                    short_type(p.type).replace(" | None", "") if p.kind == "undo_ex" else short_type(p.type)))
    over = D.RNAMES.get(pyname)
    if over:
        out = [(o or n, t) for (n, t), o in zip(out, over + [None] * len(out))]
    return out


def return_line(pyname, e):
    """The :return: text (None: returns None). One form per distinct shape; an undo slot adds "with *v_last*: ..."."""
    shapes = []
    for x in e.forms:
        for undo in ((False, True) if any(p.role == "undo" for p in x.params) else (False,)):
            r = ret_names(pyname, x, undo)
            if not r:
                continue
            txt = r[0][1] if len(r) == 1 else "[" + ", ".join(f"{n}: {t}" for n, t in r) + "]"
            if undo:
                slot = next(p.name for p in x.params if p.role == "undo")
                txt = f"with *{slot}*: {txt}"
            if txt not in shapes:
                shapes.append(txt)
    if not shapes:
        return None
    if pyname in getattr(D, "RTEXT", {}):
        return D.RTEXT[pyname]
    text = "; ".join(shapes)
    extra = D.RDESC.get(pyname)
    return f"{text} -- {extra}" if extra else text


def sig(name, x, undo=False):
    parts = []
    star = False
    for p in x.params:
        if p.role in ("out", "omitted") or (p.role == "undo" and not undo):
            continue
        if p.role == "undo":
            if not star:
                parts.append("*")
                star = True
            parts.append(p.name)
        elif p.default is not None:
            parts.append(f"{p.name}={default_text(p)}")
        else:
            parts.append(p.name)
    return f"{name}({', '.join(parts)}) -> {returns(x, undo)}"


def entry(pyname):
    e = BY[pyname]
    leaf = pyname.rsplit(".", 1)[-1]
    sigs = []
    for x in e.forms:
        sigs.append(sig(leaf, x))
        if any(p.role == "undo" for p in x.params):
            sigs.append(sig(leaf, x, True))
    pad = " " * len(".. py:function:: ")
    out = [".. py:function:: " + f"\n{pad}".join(sigs), ""]
    seen = set()
    # an undo-slot _ex form documents only what differs from its plain form (as the user's toggle_buttons_ex)
    base = BY.get(pyname[:-3]) if pyname.endswith("_ex") else None
    base_params = ({p.name for x in base.forms for p in x.params if p.role != "omitted"}
                   if base is not None and any(p.kind == "undo_ex" for x in e.forms for p in x.params) else set())
    for x in e.forms:
        for p in x.params:
            if p.role in ("out", "omitted") or p.name in seen or p.name in base_params:
                continue
            seen.add(p.name)
            desc = D.PDESC.get((pyname, p.name)) or D.PCOMMON.get(p.name)
            if desc is None:
                desc = "TODO"
            out.append(f"   :param {short_type(p.type)} {p.name}: {desc}")
    ret = return_line(pyname, e)
    if ret:
        out.append(f"   :return: {ret}")
    if len(out) > 2:
        out.append("")
    desc = D.DESC.get(pyname)
    if desc is None:
        desc = "TODO"
    for para in desc.strip("\n").split("\n\n"):
        out += ["   " + ln if ln else "" for ln in para.split("\n")] + [""]
    # Aliases, inside the entry (the user's layout): C++ aliases as name(...), docdesc.DOC_ALIASES (same thing,
    # different parameter names) with their full signatures.
    names = []
    for a in ALIASES.get(pyname, []):
        if a in D.DESC:                  # (documented on its own elsewhere)
            continue
        mod, _, leaf_a = a.rpartition(".")
        names.append((leaf_a if mod == pyname.rpartition(".")[0] else a) + "(...)")
    for a in D.DOC_ALIASES.get(pyname, []):
        names += [sig(a.rpartition(".")[2], x) for x in BY[a].forms]
    if names:
        pad = " " * len("   .. py:function:: ")
        out += ["   Aliases:" if len(names) > 1 else "   Alias:", "",
                "   .. py:function:: " + f"\n{pad}".join(names), ""]
    return "\n".join(out)


STRUCTS = {}
ENUMS = {}
INFO = emit_cpp.write(api, ents, "/dev/null")
for st in INFO["structs"]:
    STRUCTS[st.name] = st
for en in INFO["enums"]:
    ENUMS[M.enum_pyname(en)] = en
ENUM_CPP = {en.cpp_name: M.enum_pyname(en) for en in INFO["enums"]}
STRUCT_CPP = {st.cpp_name: st.name for st in INFO["structs"]}


def class_block(name):
    st = STRUCTS[name]
    out = [f".. py:class:: {name}()", ""]
    cd = D.CDESC.get((name, None))
    if cd is None:
        cd = "TODO"
    out += ["   " + ln if ln else "" for ln in cd.strip("\n").split("\n")] + [""]
    for py, fd, how in emit_cpp.field_plan(st, set(ENUM_CPP), set(STRUCT_CPP)):
        if how not in ("rw", "cstr", "callback", "none"):
            continue
        t = emit_pyi.field_type(fd, how, ENUM_CPP, STRUCT_CPP)
        out += [f"   .. py:attribute:: {py}", f"      :type: {t}", ""]
        fdesc = D.CDESC.get((name, py))
        if fdesc:
            out += ["      " + ln if ln else "" for ln in fdesc.strip("\n").split("\n")] + [""]
    return "\n".join(out)


def enum_block(name):
    en = ENUMS[name]
    out = [f".. py:class:: {name}", ""]
    ed = D.EDESC.get(name)
    if ed is None:
        ed = "TODO"
    out += ["   " + ln if ln else "" for ln in ed.strip("\n").split("\n")] + [""]
    seen = set()
    for (py, _), (_, v) in zip(emit_cpp.enum_members(en), en.values):
        if py not in seen:
            seen.add(py)
            out += [f"   .. py:attribute:: {py}", f"      :value: {v}", ""]
    return "\n".join(out)




if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] != "--entry" or len(args) < 2:
        raise SystemExit(__doc__)
    for n in args[1:]:
        if n in BY:
            print(entry(n))
        elif n in STRUCTS:
            print(class_block(n))
        elif n in ENUMS:
            print(enum_block(n))
        else:
            print(f".. (no model entry for {n}: hand-bound, or not a bound name)\n")
