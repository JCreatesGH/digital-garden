"""Render notes to standalone HTML pages + a graph JSON for visualization."""
from __future__ import annotations
import json
from .build import Garden, Note
from .links import render_links_to_html

_PAGE = """<!doctype html><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui;max-width:720px;margin:40px auto;padding:0 20px;line-height:1.6;color:#1a1a1a}}
a.wikilink{{color:#6d28d9;text-decoration:none;border-bottom:1px solid #ddd}}
.backlinks{{margin-top:40px;padding-top:16px;border-top:1px solid #eee;color:#555}}
.backlinks a{{display:block;color:#6d28d9}}</style>
<article>{body}</article>
<div class="backlinks"><strong>Linked from ({n})</strong>{back}</div>"""


def render_page(note: Note, garden: Garden) -> str:
    body_html = render_links_to_html(note.body).replace("\n\n", "</p><p>")
    back = "".join(
        f'<a href="{s}.html">{garden.notes[s].title}</a>' for s in note.backlinks
    ) or "<em>Nothing yet.</em>"
    return _PAGE.format(title=note.title, body=f"<p>{body_html}</p>",
                        n=len(note.backlinks), back=back)


def render_graph_json(garden: Garden) -> str:
    nodes = [{"id": s, "label": n.title, "degree": len(n.links) + len(n.backlinks)}
             for s, n in garden.notes.items()]
    edges = [{"source": n.slug, "target": t}
             for n in garden.notes.values() for t in n.links if t in garden.notes]
    return json.dumps({"nodes": nodes, "edges": edges}, indent=2)
