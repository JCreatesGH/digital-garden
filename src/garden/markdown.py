"""Safe Markdown -> HTML with [[wikilink]] resolution (escapes input first)."""
from __future__ import annotations
import re
from typing import Dict, Optional
from .links import slugify

_WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _escq(s: str) -> str:
    return _esc(s).replace('"', "&quot;")


def _wikilink_anchor(inner: str, resolve: Optional[Dict[str, str]]) -> str:
    parts = inner.split("|", 1)
    target = parts[0].strip()
    label = parts[1].strip() if len(parts) > 1 else target
    slug = slugify(target)
    if resolve is None:
        href, broken = slug, False
    else:
        real = resolve.get(slug)           # link-text slug -> note slug (title or filename)
        href, broken = (real or slug), real is None
    cls = "wikilink broken" if broken else "wikilink"
    return f'<a class="{cls}" href="{_escq(href)}.html">{_esc(label)}</a>'


def _emphasize(escaped: str) -> str:
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    s = re.sub(r"(^|[^*])\*([^*]+)\*", r"\1<em>\2</em>", s)
    return s


def _inline(text: str, resolve: Optional[Dict[str, str]]) -> str:
    out = []
    # Protect inline code first so Markdown/wikilinks inside it stay literal.
    for part in re.split(r"(`[^`]+`)", text):
        if len(part) >= 2 and part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{_esc(part[1:-1])}</code>")
            continue
        # Split on wikilinks so the *raw* target is slugified (escaping would
        # change the slug); the label and surrounding text are escaped.
        last = 0
        for m in _WIKILINK.finditer(part):
            out.append(_emphasize(_esc(part[last:m.start()])))
            out.append(_wikilink_anchor(m.group(1), resolve))
            last = m.end()
        out.append(_emphasize(_esc(part[last:])))
    return "".join(out)


def render_markdown(md: str, resolve: Optional[Dict[str, str]] = None) -> str:
    """Render Markdown (headings, lists, blockquotes, code, emphasis) to HTML,
    turning [[wikilinks]] into anchors. `resolve` maps a link-text slug to the
    real note slug; unknown targets get class="wikilink broken"."""
    out = []
    list_type = None
    in_code = False

    def close_list():
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    for raw in md.split("\n"):
        line = raw.rstrip()
        if line.strip().startswith("```"):
            if not in_code:
                close_list(); out.append("<pre><code>"); in_code = True
            else:
                out.append("</code></pre>"); in_code = False
            continue
        if in_code:
            out.append(_esc(raw)); continue
        h = re.match(r"^(#{1,6})\s+(.*)$", line)
        if h:
            close_list(); lvl = len(h.group(1))
            out.append(f"<h{lvl}>{_inline(h.group(2), resolve)}</h{lvl}>"); continue
        ul = re.match(r"^[-*]\s+(.*)$", line)
        ol = re.match(r"^\d+\.\s+(.*)$", line)
        if ul or ol:
            want = "ul" if ul else "ol"
            if list_type != want:
                close_list(); out.append(f"<{want}>"); list_type = want
            out.append(f"<li>{_inline((ul or ol).group(1), resolve)}</li>"); continue
        q = re.match(r"^>\s?(.*)$", line)
        if q:
            close_list(); out.append(f"<blockquote>{_inline(q.group(1), resolve)}</blockquote>"); continue
        if line.strip() == "":
            close_list(); continue
        close_list(); out.append(f"<p>{_inline(line, resolve)}</p>")

    close_list()
    if in_code:
        out.append("</code></pre>")
    return "\n".join(out)
