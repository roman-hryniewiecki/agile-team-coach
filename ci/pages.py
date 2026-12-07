#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lay out dist/ for GitLab Pages.

Every build in dist/NAME/VERSION is published at /NAME-VERSION, so each profile and each
version of it has its own stable address and nothing is ever overwritten by a later build.
A landing page is written for each one, and an index of all of them at the root.

This copies what the build already produced and committed; it does not run the build. The
documents in dist are the deliverable, so what is published is exactly what was reviewed.

    python3 ci/pages.py [--dist dist] [--out public]
"""
import html
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def option(flag, default):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


DIST = ROOT / option("--dist", "dist")
OUT = ROOT / option("--out", "public")
SITE = "Agile Team Coach"

CSS = """
*{box-sizing:border-box} body{margin:0;padding:3rem 1.5rem;background:#fbfbfa;color:#1a1a1a;
font:16px/1.6 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
main{max-width:46rem;margin:0 auto} h1{font-size:1.6rem;margin:0 0 .25rem}
p.sub{color:#6b6b6b;margin:0 0 2.5rem}
h2{font-size:.78rem;text-transform:uppercase;letter-spacing:.09em;color:#6b6b6b;
font-weight:600;margin:2.5rem 0 .75rem;padding-bottom:.4rem;border-bottom:1px solid #e3e3e0}
ul{list-style:none;margin:0;padding:0}
li{border-bottom:1px solid #ededea}
li:last-child{border-bottom:0}
a.row{display:flex;gap:1rem;align-items:baseline;padding:.7rem .25rem;text-decoration:none;color:inherit}
a.row:hover{background:#f2f2ef}
a.row .name{flex:1;color:#0b4f9e}
a.row:hover .name{text-decoration:underline}
a.row .kind{font-size:.75rem;color:#8a8a8a;text-transform:uppercase;letter-spacing:.06em}
code{background:#f0f0ed;padding:.1rem .35rem;border-radius:3px;font-size:.85em}
footer{margin-top:3rem;padding-top:1rem;border-top:1px solid #e3e3e0;color:#8a8a8a;font-size:.82rem}
"""


def page(title, subtitle, body):
    return (f"<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>"
            f"<h1>{html.escape(title)}</h1><p class=\"sub\">{subtitle}</p>{body}"
            f"<footer>Generated from the role meta-model. Do not edit by hand.</footer>"
            f"</main></body></html>\n")


def row(href, name, kind):
    return (f"<li><a class=\"row\" href=\"{html.escape(href)}\">"
            f"<span class=\"name\">{html.escape(name)}</span>"
            f"<span class=\"kind\">{html.escape(kind)}</span></a></li>")


def listing(rows):
    return f"<ul>{''.join(rows)}</ul>" if rows else "<p>Nothing here.</p>"


def version_key(name):
    """Sort 1.10 after 1.9, and anything unparsable last."""
    try:
        return (0, [int(p) for p in name.split(".")])
    except ValueError:
        return (1, [])


def landing(target, profile, version):
    """A fallback index.html for one build, listing the files it contains.

    The build normally writes its own index.html, the one-page comparison carrying the bar that
    moves between the three documents. This is only used for a build that predates that, so an
    older version directory still answers on its bare address instead of returning a 404.
    """
    docs, views = [], []
    for f in sorted(target.iterdir(), key=lambda p: p.name.lower()):
        if f.is_file() and f.name != "index.html":
            docs.append(row(f.name, f.stem, f.suffix.lstrip(".")))
    views_dir = target / "views"
    if views_dir.is_dir():
        for f in sorted(views_dir.iterdir(), key=lambda p: p.name.lower()):
            if f.is_file():
                views.append(row(f"views/{f.name}", f.stem, f.suffix.lstrip(".")))
    body = (f"<h2>Documents</h2>{listing(docs)}"
            f"<h2>Views of the model</h2>{listing(views)}"
            f"<p style=\"margin-top:2.5rem\"><a href=\"../\">All profiles and versions</a></p>")
    sub = f"Profile <code>{html.escape(profile)}</code>, version {html.escape(version)}."
    (target / "index.html").write_text(page(f"{SITE} — {profile} {version}", sub, body), encoding="utf-8")


def main():
    if not DIST.is_dir():
        raise SystemExit(f"{DIST} does not exist: nothing to publish")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    builds = []
    for profile_dir in sorted(p for p in DIST.iterdir() if p.is_dir()):
        for version_dir in sorted((v for v in profile_dir.iterdir() if v.is_dir()),
                                  key=lambda v: version_key(v.name), reverse=True):
            builds.append((profile_dir.name, version_dir.name, version_dir))

    if not builds:
        raise SystemExit(f"{DIST} holds no NAME/VERSION directory: nothing to publish")

    sections, published = [], []
    current_profile = None
    rows = []
    for profile, version, source in builds:
        slug = f"{profile}-{version}"
        target = OUT / slug
        shutil.copytree(source, target)
        if not (target / "index.html").exists():
            landing(target, profile, version)
        published.append(slug)
        if profile != current_profile:
            if rows:
                sections.append(f"<h2>{html.escape(current_profile)}</h2>{listing(rows)}")
            current_profile, rows = profile, []
        newest = " newest" if not rows else ""
        rows.append(row(f"{slug}/", f"Version {version}", f"{slug}{newest}"))
    if rows:
        sections.append(f"<h2>{html.escape(current_profile)}</h2>{listing(rows)}")

    (OUT / "index.html").write_text(
        page(SITE, "Every profile of the role model, at every version it has been published at.",
             "".join(sections)), encoding="utf-8")

    print(f"Published {len(published)} build(s) to {OUT.relative_to(ROOT)}/:")
    for slug in published:
        print("  -", slug)


if __name__ == "__main__":
    main()
