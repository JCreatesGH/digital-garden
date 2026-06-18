"""CLI: garden <notes-dir> [-o site] [--check]"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from .build import build_garden
from .render import render_page, render_graph_json


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="garden",
        description="Build a static wiki (HTML + graph.json) from interlinked Markdown notes.",
    )
    p.add_argument("notes", help="folder of .md notes")
    p.add_argument("-o", "--out", default="site", help="output folder (default: site)")
    p.add_argument("--check", action="store_true", help="exit 1 if any [[links]] are broken")
    args = p.parse_args(argv)

    src = Path(args.notes)
    if not src.is_dir():
        print(f"garden: not a directory: {src}", file=sys.stderr)
        return 2
    garden = build_garden(str(src))
    if not garden.notes:
        print(f"garden: no .md files in {src}", file=sys.stderr)
        return 2

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for slug, note in garden.notes.items():
        (out / f"{slug}.html").write_text(render_page(note, garden), encoding="utf-8")
    (out / "graph.json").write_text(render_graph_json(garden), encoding="utf-8")

    orphans = garden.orphans()
    broken = garden.broken_links()
    print(f"garden: wrote {len(garden.notes)} pages + graph.json to {out}/")
    if orphans:
        print(f"  orphans ({len(orphans)}): {', '.join(orphans)}")
    if broken:
        print(f"  broken links ({len(broken)}): " + ", ".join(f"{s}→{t}" for s, t in broken))

    return 1 if (args.check and broken) else 0


if __name__ == "__main__":
    sys.exit(main())
