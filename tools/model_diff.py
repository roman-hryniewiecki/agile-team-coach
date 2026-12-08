#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""List what changed in the model between two states, row by row.

A state is a git revision (a commit, a tag, a branch) or a folder that holds a copy of the
repository. The comparison reads the model itself, meta-model/data and meta-model/text, not
the generated documents, so it says what was decided and not how a page happens to be laid out.

    python tools/model_diff.py OLD NEW            for example: python tools/model_diff.py v1 HEAD
    python tools/model_diff.py OLD                compares OLD with the working folder

Rows are matched on the key columns that the build declares in KEYS, so a row that was edited is
reported as a changed value and not as one row removed and another added. The output is
markdown: it is the generated half of a changelog, to be read next to a written account of what
the release means.

Standard library only, Python 3.7 or later.
"""
import ast
import csv
import difflib
import io
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, TEXT = "meta-model/data", "meta-model/text"


class State:
    """One state of the repository: a folder on disk, or a git revision."""

    def __init__(self, spec):
        self.spec = spec
        self.folder = Path(spec) if spec and Path(spec).is_dir() else None
        if self.folder is None and spec is not None:
            r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "--quiet", f"{spec}^{{commit}}"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if r.returncode:
                sys.exit(f"model_diff: '{spec}' is neither a folder nor a git revision")
        if spec is None:
            self.folder, self.spec = ROOT, "the working folder"

    def names(self, folder, suffix):
        if self.folder is not None:
            base = self.folder / folder
            return sorted(p.name for p in base.glob(f"*{suffix}")) if base.is_dir() else []
        out = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", f"{self.spec}:{folder}"],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return sorted(n for n in out.stdout.decode("utf-8").splitlines() if n.endswith(suffix))

    def read(self, path):
        if self.folder is not None:
            return (self.folder / path).read_text(encoding="utf-8-sig")
        out = subprocess.run(["git", "-C", str(ROOT), "show", f"{self.spec}:{path}"], stdout=subprocess.PIPE, check=True)
        return out.stdout.decode("utf-8-sig")


def declared_keys(state):
    """The KEYS table of the build script in that state, read without running the build."""
    try:
        tree = ast.parse(state.read("meta-model/build/build.py"))
    except (OSError, subprocess.CalledProcessError, SyntaxError):
        return {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "KEYS" for t in node.targets):
            return ast.literal_eval(node.value)
    return {}


def rows_of(text):
    return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(io.StringIO(text, newline=""))]


def cell(text, limit=160):
    text = " ".join(str(text).split()).replace("|", "\\|")
    return (text[:limit - 1] + "…") if len(text) > limit else (text or "(empty)")


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(cell(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def compare_data(old, new):
    keys = {**declared_keys(old), **declared_keys(new)}
    names_old, names_new = old.names(DATA, ".csv"), new.names(DATA, ".csv")
    lines, totals = [], {"tables added": 0, "tables removed": 0, "rows added": 0, "rows removed": 0, "values changed": 0}

    for name in sorted(set(names_old) | set(names_new)):
        if name not in names_old:
            rows = rows_of(new.read(f"{DATA}/{name}"))
            totals["tables added"] += 1
            totals["rows added"] += len(rows)
            lines.append(f"### `{name}` (new table, {len(rows)} rows)\n")
            if rows:
                lines.append("Columns: " + ", ".join(f"`{c}`" for c in rows[0]) + ".\n")
            continue
        if name not in names_new:
            totals["tables removed"] += 1
            lines.append(f"### `{name}` (table removed)\n")
            continue
        a, b = rows_of(old.read(f"{DATA}/{name}")), rows_of(new.read(f"{DATA}/{name}"))
        cols_a, cols_b = (list(a[0]) if a else []), (list(b[0]) if b else [])
        key = [c for c in keys.get(name, cols_a[:1]) if c in cols_a and c in cols_b] or cols_b[:1]
        at_a = {tuple(r[c] for c in key): r for r in a}
        at_b = {tuple(r[c] for c in key): r for r in b}
        added = [k for k in at_b if k not in at_a]
        removed = [k for k in at_a if k not in at_b]
        changed = []
        for k in at_b:
            if k in at_a:
                for col in cols_b:
                    if col in cols_a and at_a[k][col] != at_b[k][col]:
                        changed.append((" / ".join(k), col, at_a[k][col], at_b[k][col]))
        cols_added, cols_removed = [c for c in cols_b if c not in cols_a], [c for c in cols_a if c not in cols_b]
        if not (added or removed or changed or cols_added or cols_removed):
            continue
        totals["rows added"] += len(added)
        totals["rows removed"] += len(removed)
        totals["values changed"] += len(changed)
        lines.append(f"### `{name}`\n")
        if cols_added:
            lines.append("Columns added: " + ", ".join(f"`{c}`" for c in cols_added) + ".\n")
        if cols_removed:
            lines.append("Columns removed: " + ", ".join(f"`{c}`" for c in cols_removed) + ".\n")
        if changed:
            lines.append(table(["Row", "Column", "Before", "After"], changed) + "\n")
        if added:
            lines.append("Rows added: " + ", ".join(f"`{' / '.join(k)}`" for k in added) + ".\n")
        if removed:
            lines.append("Rows removed: " + ", ".join(f"`{' / '.join(k)}`" for k in removed) + ".\n")
    return lines, totals


def compare_text(old, new):
    lines = []
    names_old, names_new = old.names(TEXT, ".md"), new.names(TEXT, ".md")
    for name in sorted(set(names_old) | set(names_new)):
        a = old.read(f"{TEXT}/{name}").splitlines() if name in names_old else []
        b = new.read(f"{TEXT}/{name}").splitlines() if name in names_new else []
        if a == b:
            continue
        diff = [d for d in difflib.unified_diff(a, b, lineterm="", n=0) if not d.startswith(("---", "+++", "@@"))]
        minus, plus = sum(d.startswith("-") for d in diff), sum(d.startswith("+") for d in diff)
        lines.append(f"### `{name}`: {plus} line(s) added or reworded, {minus} removed or replaced\n")
        lines.append(table(["", "Line"], [["before" if d.startswith("-") else "after", d[1:]] for d in diff[:40]]) + "\n")
        if len(diff) > 40:
            lines.append(f"({len(diff) - 40} further changed lines not shown.)\n")
    return lines


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    old, new = State(argv[0]), State(argv[1] if len(argv) > 1 else None)
    data_lines, totals = compare_data(old, new)
    text_lines = compare_text(old, new)
    print(f"# Changes in the model: {old.spec} to {new.spec}\n")
    print("Summary: " + ", ".join(f"{n} {what}" for what, n in totals.items()) + f"; {len(text_lines) // 2} text file(s) changed.\n")
    print("## Data\n")
    print("\n".join(data_lines) if data_lines else "No change.\n")
    print("## Text of the role documents\n")
    print("\n".join(text_lines) if text_lines else "No change.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
