"""Check the imgee docs against the API -- the pages are the master; nothing is rewritten.

    python3 check.py            report problems (exit status 1 if any)

The pages (docs/source/development/modules/imgee*.rst) are hand-maintained. The API is what the .pyi stubs under
src/imgee declare (generated from ImGee's headers, plus the hand bindings and imgee/__init__.py's context
managers; gen/tools/stub_check.py keeps the stubs true to the compiled module). Checked:

  * every public function, class and enum is documented, and nothing documented has gone;
  * each documented signature line names the parameters of one of the function's forms, in order (a list ending in
    "..." matches any form starting so); every form of the function is documented; defaults agree;
  * the return annotation, where the page gives one;
  * :param lines name real parameters, and every parameter has one (entries showing a signature);
  * a class's attributes and an enum's members.

Descriptions, examples, images, headings and order are never looked at. For a new function, `docbuild.py --entry
NAME` prints a starter entry to paste.
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# The pages are XPPython3's (docs/source/development/modules/imgee*.rst): say where with IMGEE_DOCS_DIR.
DOCS = os.environ.get("IMGEE_DOCS_DIR", "")
STUBS = os.path.abspath(os.path.join(HERE, "..", "..", "src", "imgee"))
ROOT = os.environ.get("IMGEE_DOCS_MODULE", "xp_imgui.imgee")       # the pages' py:currentmodule (imgee, once moved)

# Bound but deliberately not documented (user decisions): not reported as missing.
UNDOCUMENTED = {
    # C++ aliases of documented functions (2026-12-18: "do not add aliases")
    "select_pulldown_md", "get_last_popup_height", "activity_spinner", "progress_dial", "countdown_dial",
    "get_default_restore_button_label", "set_default_restore_button_label",
}

# ---- the API, from the stubs --------------------------------------------------------------------------------------

STUB_MODULES = {"__init__.pyi": "", "themes.pyi": "themes", "markdown/__init__.pyi": "markdown",
                "markdown/timed_tooltip.pyi": "markdown.timed_tooltip", "timed_tooltip/__init__.pyi": "timed_tooltip",
                "timed_tooltip/markdown.pyi": "timed_tooltip.markdown"}


def _norm_type(t):
    """Types as the pages write them (ImVec2Like is shown as ImVec2, Sequence[str] as list[str], ...)."""
    t = t.replace("ImVec2Like", "ImVec2").replace("Sequence[str]", "list[str]").replace("ImGuiStyle", "Style")
    t = re.sub(r"\bTuple\[", "tuple[", t.strip())
    if t.startswith("(") and t.endswith(")"):
        t = "tuple[" + t[1:-1] + "]"
    t = re.sub(r"\b(imgui|imgee|xp_imgui\.imgui|xp_imgui\.imgee)\.", "", t)
    return t.replace(" ", "").replace('"', "").replace("'", "")


def _norm_default(d):
    d = re.sub(r"\b(imgui|imgee)\.", "", d.strip()).replace('"', "'")
    try:
        v = ast.literal_eval(d)
        return repr(tuple(float(x) for x in v) if isinstance(v, (tuple, list)) else
                    float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)
    except (ValueError, SyntaxError, TypeError):
        return d


class Form:
    def __init__(self, params, defaults, ret):
        self.params, self.defaults, self.ret = params, defaults, ret      # [name], {name: default}, str | None


def _form(fn):
    a = fn.args
    params, defaults = [], {}
    pos = a.posonlyargs + a.args
    for p, d in zip(pos[len(pos) - len(a.defaults):], a.defaults):
        defaults[p.arg] = ast.unparse(d)
    for p, d in zip(a.kwonlyargs, a.kw_defaults):
        if d is not None:
            defaults[p.arg] = ast.unparse(d)
    params = [p.arg for p in pos if p.arg != "self"] + (["*"] if a.kwonlyargs else []) + [p.arg for p in a.kwonlyargs]
    return Form(params, defaults, ast.unparse(fn.returns) if fn.returns else None)


def load_api():
    funcs, classes, enums = {}, {}, {}           # full name -> [Form] / {attr} / {member}
    for rel, mod in STUB_MODULES.items():
        path = os.path.join(STUBS, rel)
        if not os.path.exists(path):
            continue
        prefix = ROOT + ("." + mod if mod else "")
        for node in ast.parse(open(path).read()).body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                funcs.setdefault(f"{prefix}.{node.name}", []).append(_form(node))
            elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                bases = {ast.unparse(b) for b in node.bases}
                names = set()
                for b in node.body:
                    if isinstance(b, ast.AnnAssign) and isinstance(b.target, ast.Name):
                        names.add(b.target.id)
                    elif isinstance(b, ast.Assign):
                        names |= {t.id for t in b.targets if isinstance(t, ast.Name)}
                    elif isinstance(b, ast.FunctionDef):
                        names.add(b.name)               # methods and properties
                names = {n for n in names if not n.startswith("_")}
                if any(x.startswith("enum.") or x in ("IntFlag", "IntEnum", "Enum") for x in bases):
                    enums[f"{prefix}.{node.name}"] = names
                else:
                    classes[f"{prefix}.{node.name}"] = names
    return funcs, classes, enums


# ---- the pages ----------------------------------------------------------------------------------------------------

class Doc:
    def __init__(self, kind, name, page, line, indent):
        self.kind, self.name, self.page, self.line, self.indent = kind, name, page, line, indent
        self.sigs = []          # [(params text, return text | None)]
        self.params = []        # :param names
        self.attrs = set()      # class attributes / enum members
        self.alias_of = None
        self.siblings = []      # other names sharing this entry (signature lines naming another function)


DIRECTIVE = re.compile(r"^(\s*)\.\. py:(function|class|attribute|property|method|data)::\s*(.*)$")
MODULE = re.compile(r"^\.\. py:(?:current)?module::\s*(\S+)")
PARAM = re.compile(r"^\s*:param\s+([^:]*?)(\*{0,2}\w+)\s*:")      # :param [type] name:  (to the FIRST colon)


def parse_page(path):
    page = os.path.basename(path)
    lines = open(path).read().split("\n")
    module, docs, stack = ROOT, [], []          # stack: open Doc entries by indent
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = MODULE.match(ln)
        if m:
            module = m.group(1)
            stack = []
            i += 1
            continue
        d = DIRECTIVE.match(ln)
        if d:
            indent, kind, text = len(d.group(1)), d.group(2), d.group(3)
            while stack and stack[-1].indent >= indent:
                stack.pop()
            parent = stack[-1] if stack else None
            if kind in ("attribute", "property", "method", "function") and parent is not None and parent.kind == "class":
                parent.attrs.add(re.match(r"([\w.]+)", text.strip()).group(1))
                i += 1
                continue
            name = re.match(r"([\w.]+)", text).group(1)
            doc = Doc(kind if kind != "method" else "function", (module, name), page, i + 1, indent)
            if parent is not None and parent.kind == "function" and kind == "function":
                doc.alias_of = parent
            docs.append(doc)
            if kind == "function":
                doc.sigs.append(_split_sig(text))
                cont = indent + len(".. py:function:: ")
                while i + 1 < len(lines) and lines[i + 1].startswith(" " * cont) and \
                        re.match(r"^\s*[\w.]+\(", lines[i + 1]) and not lines[i + 1].strip().startswith(":"):
                    i += 1
                    other = re.match(r"([\w.]+)", lines[i].strip()).group(1)
                    if other == name:
                        doc.sigs.append(_split_sig(lines[i].strip()))
                    else:                         # a grouped entry: another function documented here
                        sib = next((x for x in doc.siblings if x.name[1] == other), None)
                        if sib is None:
                            sib = Doc("function", (module, other), page, i + 1, indent)
                            sib.alias_of = doc.alias_of
                            sib.group_head = doc
                            doc.siblings.append(sib)
                            docs.append(sib)
                        sib.sigs.append(_split_sig(lines[i].strip()))
            stack.append(doc)
            i += 1
            continue
        p = PARAM.match(ln)
        if p and stack:
            ind = len(ln) - len(ln.lstrip())
            owner = next((s for s in reversed(stack) if s.indent < ind), None)
            if owner is not None and owner.kind == "function":
                owner.params.append(p.group(2))
                for sib in owner.siblings:
                    sib.params.append(p.group(2))
        i += 1
    return docs


def _split_sig(text):
    text = text.strip()
    m = re.match(r"^[\w.]+\(", text)
    if not m:
        return (None, None)
    depth, i = 1, m.end()
    while i < len(text) and depth:
        depth += {"(": 1, "[": 1, ")": -1, "]": -1}.get(text[i], 0)
        i += 1
    rest = text[i:].strip()
    return (text[m.end():i - 1], rest[2:].strip() if rest.startswith("->") else None)


def _split_params(text):
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    names, defaults = [], {}
    for p in out:
        n, _, dflt = p.partition("=")
        n = n.strip()
        names.append(n)
        if dflt:
            defaults[n] = dflt.strip()
    return names, defaults


def resolve(module, name, known):
    """A documented name -> the API's full name: relative to the page's module, or (dotted) to imgee itself."""
    for full in (f"{module}.{name}", f"{ROOT}.{name}"):
        if full in known:
            return full
    return f"{module}.{name}"


# ---- the check ----------------------------------------------------------------------------------------------------

def check():
    funcs, classes, enums = load_api()
    if not os.path.isdir(DOCS):
        sys.exit("set IMGEE_DOCS_DIR to XPPython3's docs/source/development/modules")
    pages = sorted(f for f in os.listdir(DOCS) if re.match(r"imgee.*\.rst$", f))
    problems = []

    def bad(doc, msg):
        problems.append(f"{doc.page}:{doc.line}: {msg}")

    seen = set()
    for f in pages:
        for doc in parse_page(os.path.join(DOCS, f)):
            if doc.kind == "data":
                continue
            module, name = doc.name
            if doc.kind == "class":
                full = resolve(module, name, set(classes) | set(enums))
                seen.add(full)
                if full in enums:
                    missing, extra = enums[full] - doc.attrs, doc.attrs - enums[full]
                    if missing:
                        bad(doc, f"enum {name}: members not documented: {sorted(missing)}")
                    if extra:
                        bad(doc, f"enum {name}: documented members which do not exist: {sorted(extra)}")
                elif full in classes:
                    missing, extra = classes[full] - doc.attrs, doc.attrs - classes[full]
                    if missing:
                        bad(doc, f"class {name}: attributes not documented: {sorted(missing)}")
                    if extra:
                        bad(doc, f"class {name}: documented attributes which do not exist: {sorted(extra)}")
                else:
                    bad(doc, f"class {name}: not in the API")
                continue
            full = resolve(module, name, set(funcs))
            dparams = _split_params(doc.sigs[0][0])[0] if doc.sigs and doc.sigs[0][0] not in (None, "...") else None
            if dparams is not None and not (full in funcs and any(dparams == fm.params for fm in funcs[full])):
                # the right function, documented under the wrong module (a short name resolves elsewhere)
                elsewhere = [f for f in funcs if f.endswith("." + name) and f != full and
                             any(dparams == fm.params for fm in funcs[f])]
                if elsewhere:
                    pick = next((f for f in elsewhere if f not in seen), elsewhere[0])
                    bad(doc, f"{name}: documented in {module}, but it is " + " or ".join(sorted(elsewhere)) +
                             f" -- put '.. py:currentmodule:: {pick.rpartition('.')[0]}' before it")
                    seen.add(pick)
                    continue
            seen.add(full)
            if full not in funcs:
                bad(doc, f"{name}: not in the API" + (" (an alias listed under another entry)" if doc.alias_of else ""))
                continue
            forms = funcs[full]
            shown = [(p, r) for p, r in doc.sigs if p is not None and p.strip() != "..."]
            if not shown:
                continue                                  # an alias shown as name(...)
            covered = set()
            for ptext, rtext in shown:
                names, dflts = _split_params(ptext)
                prefix = names and names[-1] == "..."
                want = names[:-1] if prefix else names
                match = [k for k, fm in enumerate(forms)
                         if (fm.params[:len(want)] == want if prefix else fm.params == want)]
                if not match:
                    alts = " | ".join("(" + ", ".join(fm.params) + ")" for fm in forms)
                    bad(doc, f"{name}({ptext}): parameters do not match the API {alts}")
                    continue
                covered.update(match)
                fm = forms[match[0]]
                for n, d in dflts.items():
                    if n in fm.defaults and fm.defaults[n] != "..." and _norm_default(d) != _norm_default(fm.defaults[n]):
                        bad(doc, f"{name}: default {n}={d}, the API has {n}={fm.defaults[n]}")
                    elif n not in fm.defaults:
                        bad(doc, f"{name}: {n} has no default in the API")
                for n, d in fm.defaults.items():
                    if n in names and n not in dflts and not prefix:
                        bad(doc, f"{name}: {n} has a default in the API ({d}), not shown")
                if rtext and fm.ret and _norm_type(rtext) != _norm_type(fm.ret) and \
                        not any(_norm_type(rtext) == _norm_type(f2.ret or "") for f2 in (forms[k] for k in match)):
                    bad(doc, f"{name}: returns {rtext}, the API returns {fm.ret}")
            if not any(p.strip().endswith("...") for p, _ in shown) and len(covered) < len(forms):
                for k, fm in enumerate(forms):
                    if k not in covered:
                        bad(doc, f"{name}: form ({', '.join(fm.params)}) not documented")
            api_params = {n for fm in forms for n in fm.params if n != "*"}
            group = [doc] + doc.siblings if doc.siblings else ([doc.group_head] + doc.group_head.siblings
                                                                if getattr(doc, "group_head", None) else [doc])
            if len(group) > 1:
                for g in group:
                    gfull = resolve(g.name[0], g.name[1], set(funcs))
                    api_params |= {n for fm in funcs.get(gfull, []) for n in fm.params if n != "*"}
            for p in doc.params:
                if p not in api_params:
                    bad(doc, f"{name}: :param {p}: is not a parameter (the API has {sorted(api_params)})")
            if doc.params:
                for n in sorted(api_params - set(doc.params)):
                    shown_names = {x for pt, _ in shown for x in _split_params(pt)[0]}
                    if n in shown_names and len(group) == 1:
                        bad(doc, f"{name}: parameter {n} has no :param line")
    for full in sorted(set(funcs) | set(classes) | set(enums)):
        if full not in seen and full[len(ROOT) + 1:] not in UNDOCUMENTED:
            problems.append(f"not documented: {full[len(ROOT) + 1:]}")
    return problems


if __name__ == "__main__":
    probs = check()
    for p in probs:
        print(p)
    print(f"{len(probs)} problem(s)" if probs else "docs match the API")
    sys.exit(1 if probs else 0)
