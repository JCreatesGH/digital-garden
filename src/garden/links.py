"""Parse [[wikilinks]] and titles from Markdown."""
from __future__ import annotations
import re
from typing import List

_WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")
_H1 = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def slugify(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    return s.strip("-") or "untitled"


def extract_links(markdown: str) -> List[str]:
    """Return target slugs for each [[Wiki Link]] (alias form [[Target|Label]] supported)."""
    out: List[str] = []
    seen = set()
    for m in _WIKILINK.finditer(markdown):
        target = m.group(1).split("|", 1)[0].strip()
        slug = slugify(target)
        if slug not in seen:
            seen.add(slug)
            out.append(slug)
    return out


def extract_title(markdown: str, fallback: str) -> str:
    m = _H1.search(markdown)
    return m.group(1).strip() if m else fallback


def render_links_to_html(markdown: str) -> str:
    """Turn [[Wiki Link]] into anchor tags (keeps the rest of the text as-is)."""
    def repl(m):
        parts = m.group(1).split("|", 1)
        target = parts[0].strip()
        label = parts[1].strip() if len(parts) > 1 else target
        return f'<a class="wikilink" href="{slugify(target)}.html">{label}</a>'
    return _WIKILINK.sub(repl, markdown)
