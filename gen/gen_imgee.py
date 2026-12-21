#!/usr/bin/env python3
"""Generate imgee's Python bindings for ImGee from its C++ headers (external/ImGee).

    python3 gen_imgee.py review      # API_REVIEW.md: what is bound, how, what is excluded and why
    python3 gen_imgee.py generate    # the review, plus cpp/generated_imgee.cpp and the .pyi stubs in src/imgee

Needs libclang's Python bindings (`pip install libclang`). After updating the ImGee submodule, run
`review` and read the diff of API_REVIEW.md: new functions that need a decision stop `generate`.
Decisions are in policy.py; hand.cpp has the functions bound by hand (policy.HAND).
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import emit_cpp  # noqa: E402
import emit_pyi  # noqa: E402
import model  # noqa: E402
import policy  # noqa: E402

IMGEE_DIR = os.path.abspath(os.path.join(HERE, "..", "cpp"))
STUB_DIR = os.path.abspath(os.path.join(HERE, "..", "src", "imgee"))


def check_hand() -> None:
    """Every policy.HAND function must be bound in hand.cpp (by its snake_case name)."""
    src = open(os.path.join(IMGEE_DIR, "hand.cpp")).read()
    missing = [q for q in policy.HAND if f'"{model.snake(q.rsplit("::", 1)[1])}"' not in src]
    if missing:
        raise SystemExit("hand.cpp does not bind: " + ", ".join(missing))


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "review"
    if cmd not in ("review", "generate"):
        print(__doc__)
        return 2
    api, groups = model.load()
    model.write_review(api, groups, os.path.join(HERE, "API_REVIEW.md"))
    c = collections.Counter(g.status for g in groups)
    print(f"ImGee {api.version}: {dict(c)} -> API_REVIEW.md")
    if cmd == "generate":
        check_hand()
        ents = model.entries(groups)
        info = emit_cpp.write(api, ents, os.path.join(IMGEE_DIR, "generated_imgee.cpp"))
        files = emit_pyi.write(api, ents, info, STUB_DIR)
        print(f"{sum(len(e.forms) for e in ents)} overloads in {len(ents)} functions, {len(info['enums'])} enums, "
              f"{len(info['structs'])} structs -> generated_imgee.cpp, {len(files)} stubs")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
