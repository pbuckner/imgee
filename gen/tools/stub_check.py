"""Compare the imgee .pyi stubs with the runtime module, name by name (and struct fields).

    python -I gen/tools/stub_check.py       (a Python 3.12 with this imgee installed: pip install dist/imgee-*.whl)
"""
import ast
import os

import imgee

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "imgee")    # this checkout's stubs
stubs = {"": "__init__.pyi", "markdown": "markdown/__init__.pyi", "markdown.timed_tooltip": "markdown/timed_tooltip.pyi",
         "timed_tooltip": "timed_tooltip/__init__.pyi", "timed_tooltip.markdown": "timed_tooltip/markdown.pyi"}
bad = 0
for mod, f in stubs.items():
    rt = imgee
    for p in filter(None, mod.split(".")):
        rt = getattr(rt, p)
    tree = ast.parse(open(os.path.join(D, f)).read())
    names = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    names |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    names |= {n.target.id for n in tree.body if isinstance(n, ast.AnnAssign)}
    names |= {a.asname for n in tree.body if isinstance(n, ast.ImportFrom) and n.level == 1 for a in n.names}
    rtn = {n for n in dir(rt) if not n.startswith("_")}
    if mod == "":
        names.discard("Color")
    miss_rt = sorted(names - rtn - {"Color"})
    miss_stub = sorted(rtn - names)
    if miss_rt or miss_stub:
        bad += 1
        print(mod or "imgee", "stub-only:", miss_rt, "runtime-only:", miss_stub)
    # classes: fields
    for n in tree.body:
        if isinstance(n, ast.ClassDef) and hasattr(rt, n.name):
            sf = {a.target.id for a in n.body if isinstance(a, ast.AnnAssign)}
            rf = {x for x in dir(getattr(rt, n.name)) if not x.startswith("_")}
            if sf - rf:
                print("  ", n.name, "fields missing at runtime:", sorted(sf - rf)); bad += 1
print("modules checked:", len(stubs), "problems:", bad)
