"""Resolve every `imgee.X.Y` name used in the given Python files against the runtime module.

    python -I gen/tools/name_check.py FILE...   (a Python 3.12 with this imgee installed)

(An `imgee.h` hit is a comment naming the C++ header: ignore it.)"""
import re
import sys

import imgee
bad = 0
for path in sys.argv[1:]:
    src = open(path).read()
    for name in sorted(set(re.findall(r"(?<![\w.])imgee((?:\.[A-Za-z_]\w*)+)", src))):
        obj = imgee
        for part in name[1:].split("."):
            if not hasattr(obj, part):
                # stop at instance attributes (e.g. imgee.BadgeVariant.success is fine; enum members exist)
                print(f"{path.split('/')[-1]}: imgee{name}  (no '{part}')"); bad += 1
                break
            obj = getattr(obj, part)
print("unresolved:", bad)
