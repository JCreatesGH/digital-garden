"""Render notes to standalone HTML pages + a graph JSON for visualization."""
from __future__ import annotations
import json
from .build import Garden, Note
from .markdown import render_markdown, _esc

_PAGE = """<!doctype html><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui;max-width:720px;margin:40px auto;padding:0 20px;line-height:1.6;color:#1a1a1a}}
a.wikilink{{color:#6d28d9;text-decoration:none;border-bottom:1px solid #ddd}}
a.wikilink.broken{{color:#b91c1c;border-bottom:1px dashed #b91c1c}}
pre{{background:#f6f6f8;padding:14px;border-radius:8px;overflow:auto}}
blockquote{{border-left:3px solid #ddd;margin:0;padding-left:14px;color:#555}}
.backlinks{{margin-top:40px;padding-top:16px;border-top:1px solid #eee;color:#555}}
.backlinks a{{display:block;color:#6d28d9}}</style>
<article>{body}</article>
<div class="backlinks"><strong>Linked from ({n})</strong>{back}</div>"""


def render_page(note: Note, garden: Garden) -> str:
    body_html = render_markdown(note.body, resolve=garden.resolve)
    back = "".join(
        f'<a href="{s}.html">{_esc(garden.notes[s].title)}</a>' for s in note.backlinks
    ) or "<em>Nothing yet.</em>"
    return _PAGE.format(title=_esc(note.title), body=body_html,
                        n=len(note.backlinks), back=back)


def render_graph_json(garden: Garden) -> str:
    nodes = [{"id": s, "label": n.title, "degree": len(n.links) + len(n.backlinks)}
             for s, n in garden.notes.items()]
    edges = [{"source": n.slug, "target": t}
             for n in garden.notes.values() for t in n.links if t in garden.notes]
    return json.dumps({"nodes": nodes, "edges": edges}, indent=2)
