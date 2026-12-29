"""Builds DFA diagrams (PNG) in docs/dfa/. Requires Graphviz to be installed (the `dot` command).

Run from the project root:  python docs/make_diagrams.py
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from lexer.dfa import IDENT_DFA, NUMBER_DFA  # noqa: E402
from lexer.lexer import OPERATOR_DFA  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "dfa"


def main() -> int:
    OUT.mkdir(exist_ok=True)
    for dfa in (IDENT_DFA, NUMBER_DFA, OPERATOR_DFA):
        dot_file = OUT / f"{dfa.name.lower()}.dot"
        dot_file.write_text(dfa.to_dot(), encoding="utf-8")
        if shutil.which("dot"):
            png = dot_file.with_suffix(".png")
            subprocess.run(["dot", "-Tpng", str(dot_file), "-o", str(png)], check=True)
            print("created:", png)
        else:
            print("Graphviz not found: only created", dot_file)
    return 0


if __name__ == "__main__":
    sys.exit(main())
