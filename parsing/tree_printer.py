"""Prints the AST to the console with indentation (generic, via dataclasses.fields)."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from typing import Any


def format_ast(node: Any, level: int = 0) -> str:
    pad = "  " * level
    scalars: list[str] = []
    children: list[tuple[str, Any]] = []
    for f in fields(node):
        if f.name == "line":
            continue
        value = getattr(node, f.name)
        if is_dataclass(value) or isinstance(value, list):
            children.append((f.name, value))
        elif value is not None:
            scalars.append(f"{f.name}={value!r}")
    head = type(node).__name__ + (f"({', '.join(scalars)})" if scalars else "")
    lines = [pad + head]
    for name, value in children:
        if isinstance(value, list):
            if not value:
                continue
            lines.append(f"{pad}  {name}:")
            lines.extend(format_ast(item, level + 2) for item in value)
        else:
            lines.append(f"{pad}  {name}:")
            lines.append(format_ast(value, level + 2))
    return "\n".join(lines)
