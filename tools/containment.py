#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check that nothing specific to an organisation is about to reach the shared repository.

The rule (README.md, "The containment rule"): everything specific to an organisation lives in
profiles/NAME and dist/NAME, and nowhere else, commit messages included. This script is the
check for that rule. It looks for two things:

  1. Terms from a local list, .containment-terms at the top of the repository. The list names
     what must not be published (an employer, a host, a login), so it is itself never
     committed: .gitignore lists it, and this script fails if it is tracked.
  2. A few generic traces that are wrong in any shared file: a link to a local file, a home
     folder, a user profile path.

Usage:
    python tools/containment.py                  the files git tracks or would add, and every commit message
    python tools/containment.py --staged         what is staged for the next commit          (pre-commit hook)
    python tools/containment.py --message FILE   one commit message                          (commit-msg hook)
    python tools/containment.py --pre-push       the commits about to be pushed, from stdin  (pre-push hook)
    python tools/containment.py --range A..B     the commits of a range: messages, identities, file versions
    python tools/containment.py --install-hooks  point this clone's git hooks at tools/hooks

    --require-terms   fail when the local list is missing (the hooks use this: they do not run blind)
    --show            print the text that matched (off by default, so that a log does not repeat it)
    --quiet           print nothing when the check passes

Exit code 0 when clean, 1 when something was found, 2 when the check could not run.
Standard library only, Python 3.7 or later.
"""
import io
import os
import re
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS_FILE = Path(os.environ.get("CONTAINMENT_TERMS", ROOT / ".containment-terms"))
GENERIC = "generic"          # dist/generic is the shared build; every other dist/NAME belongs to a profile

# Generic traces. Written so that this file does not match itself.
BUILT_IN = [
    ("a link to a local file", r"file:/{3}"),
    ("a home folder", r"(?<![A-Za-z0-9.])/home/[A-Za-z0-9_.-]+/"),
    ("a user profile path", r"[A-Za-z]:\\Users\\[^\\\s\"']+|(?<![A-Za-z0-9.])/Users/[A-Za-z0-9_.-]+/"),
]

TEMPLATE = """# Terms that must never reach the shared repository: one regular expression per line,
# matched without regard to case. Lines that start with # are comments.
# This file is local. It is listed in .gitignore and must never be committed.
#
# Examples (replace with your own):
#   acme\\s*corp
#   build-runner-42
"""


def git(*args, data=None, check=True):
    r = subprocess.run(["git", "-C", str(ROOT), *args], input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip() or f"git {' '.join(args)} failed")
    return r.stdout


def in_git():
    try:
        return git("rev-parse", "--is-inside-work-tree").strip() == b"true"
    except (RuntimeError, OSError):
        return False


def load_patterns(require):
    patterns = [(label, re.compile(rx.encode(), re.I)) for label, rx in BUILT_IN]
    if not TERMS_FILE.exists():
        if require:
            sys.exit(f"containment: {TERMS_FILE.name} is missing, so the check would run blind.\n"
                     f"Create it with:  python tools/containment.py --install-hooks\n"
                     f"then list the terms that must not be published. An empty list is allowed.")
        return patterns, False
    for n, line in enumerate(TERMS_FILE.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            patterns.append((f"term on line {n} of the local list", re.compile(line.encode(), re.I)))
        except re.error as exc:
            sys.exit(f"containment: line {n} of {TERMS_FILE.name} is not a valid regular expression ({exc})")
    return patterns, True


def allowed(path):
    """Paths where an organisation's own content belongs."""
    parts = Path(path).as_posix().split("/")
    if parts[0] == "profiles":
        return True
    return parts[0] == "dist" and len(parts) > 1 and parts[1] != GENERIC


def views(path, data):
    """The bytes to search: the file itself, and what is packed inside a PDF or an office file."""
    out = [data]
    low = path.lower()
    if low.endswith(".pdf"):
        for m in re.finditer(rb"stream\r?\n", data):
            try:
                out.append(zlib.decompressobj().decompress(data[m.end():m.end() + 8_000_000]))
            except zlib.error:
                pass
    elif low.endswith((".xlsx", ".docx", ".pptx")):
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
            out += [z.read(n) for n in z.namelist()]
        except zipfile.BadZipFile:
            pass
    return out


def search(where, data, patterns, findings, path=""):
    for view in views(path, data):
        for label, pattern in patterns:
            for m in pattern.finditer(view):
                line = view.count(b"\n", 0, m.start()) + 1
                findings.append((where, line if view is data else None, label, m.group(0).decode("utf-8", "replace")))
                break   # one finding per pattern and view is enough to act on


def check_files_on_disk(paths, patterns, findings):
    for path in paths:
        if allowed(path):
            continue
        full = ROOT / path
        if full.is_file():
            search(path, full.read_bytes(), patterns, findings, path)


def check_commits(revs, patterns, findings):
    for rev in revs:
        text = git("log", "-1", "--format=%an <%ae>%n%cn <%ce>%n%B", rev)
        search(f"commit {rev[:7]} (message or identity)", text, patterns, findings)


def worktree(patterns, findings):
    if in_git():
        if git("ls-files", "--", TERMS_FILE.name).strip():
            findings.append((TERMS_FILE.name, None, "the local list is tracked by git; it must never be committed", ""))
        listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0")
        check_files_on_disk([p.decode() for p in listed if p], patterns, findings)
        try:
            check_commits(git("rev-list", "HEAD").decode().split(), patterns, findings)
        except RuntimeError:
            pass    # no commit yet
    else:
        # not a git checkout, for example an exported copy: check the files that are there
        skip = {".git", "__pycache__", ".venv-build", "public"}
        paths = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                 if p.is_file() and not skip.intersection(p.relative_to(ROOT).parts) and p != TERMS_FILE]
        check_files_on_disk(paths, patterns, findings)


def staged(patterns, findings):
    names = [p.decode() for p in git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").split(b"\0") if p]
    for path in names:
        if path == TERMS_FILE.name:
            findings.append((path, None, "the local list is staged; it must never be committed", ""))
        elif not allowed(path):
            search(path, git("cat-file", "blob", f":{path}"), patterns, findings, path)


def message(file, patterns, findings):
    lines = [l for l in Path(file).read_bytes().splitlines() if not l.startswith(b"#")]
    search("the commit message", b"\n".join(lines), patterns, findings)


def commit_range(spec, patterns, findings):
    """Messages, identities and every file version that the commits of a range bring in."""
    revs = git("rev-list", *spec).decode().split()
    check_commits(revs, patterns, findings)
    seen = set()
    for line in git("rev-list", "--objects", *spec).decode("utf-8", "replace").splitlines():
        sha, _, path = line.partition(" ")
        if not path or sha in seen or allowed(path):
            continue
        seen.add(sha)
        if git("cat-file", "-t", sha).strip() == b"blob":
            if path == TERMS_FILE.name:
                findings.append((path, None, "the local list is in a commit; it must never be published", ""))
            search(f"{path} (version {sha[:7]})", git("cat-file", "blob", sha), patterns, findings, path)


def pre_push(patterns, findings):
    """Git gives one line per ref on stdin: local ref, local id, remote ref, remote id."""
    zero = "0" * 40
    for line in sys.stdin.read().splitlines():
        parts = line.split()
        if len(parts) != 4 or parts[1] == zero:
            continue    # a deleted ref publishes nothing
        local, remote = parts[1], parts[3]
        # everything this push would add to what the remote already has
        spec = [local, f"^{remote}"] if remote != zero else [local, "--not", "--remotes"]
        if remote != zero and git("cat-file", "-t", remote, check=False).strip() != b"commit":
            spec = [local, "--not", "--remotes"]    # the remote moved on and its tip is not here yet
        commit_range(spec, patterns, findings)


def install_hooks():
    if not in_git():
        sys.exit("containment: this is not a git checkout, so there are no hooks to install")
    git("config", "core.hooksPath", "tools/hooks")
    print("Git hooks for this clone now come from tools/hooks (pre-commit, commit-msg, pre-push).")
    if not TERMS_FILE.exists():
        TERMS_FILE.write_text(TEMPLATE, encoding="utf-8")
        print(f"Created {TERMS_FILE.name}. List in it the terms that must not be published; it is never committed.")
    else:
        print(f"{TERMS_FILE.name} is already there and was left as it is.")


def main(argv):
    if "--install-hooks" in argv:
        install_hooks()
        return 0
    show, quiet = "--show" in argv, "--quiet" in argv
    patterns, has_terms = load_patterns("--require-terms" in argv)
    findings = []
    try:
        if "--staged" in argv:
            what = "the staged changes"
            staged(patterns, findings)
        elif "--message" in argv:
            what = "the commit message"
            message(argv[argv.index("--message") + 1], patterns, findings)
        elif "--pre-push" in argv:
            what = "the commits about to be pushed"
            pre_push(patterns, findings)
        elif "--range" in argv:
            what = "the commit range"
            commit_range([argv[argv.index("--range") + 1]], patterns, findings)
        else:
            what = "the files and the commit messages"
            worktree(patterns, findings)
    except (RuntimeError, IndexError, OSError) as exc:
        print(f"containment: the check could not run ({exc})")
        return 2

    if findings:
        print(f"containment: FAILED. {len(findings)} place(s) in {what} hold something that must not be shared:")
        for where, line, label, text in findings:
            spot = f"{where}:{line}" if line else where
            print(f"  - {spot}: {label}" + (f"  [{text}]" if show and text else ""))
        print("Everything specific to an organisation belongs in profiles/NAME and dist/NAME. "
              "Run with --show to see the matching text.")
        return 1
    if not quiet:
        note = "" if has_terms else f" No {TERMS_FILE.name} here, so only the generic traces were looked for."
        print(f"containment: nothing found in {what}.{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
