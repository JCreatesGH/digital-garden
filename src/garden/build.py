"""Build the link graph: forward links + backlinks across all notes."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List
from .links import slugify, extract_links, extract_title


@dataclass
class Note:
    slug: str
    title: str
    body: str
    links: List[str] = field(default_factory=list)        # outgoing slugs
    backlinks: List[str] = field(default_factory=list)     # incoming slugs


@dataclass
class Garden:
    notes: Dict[str, Note]
    resolve: Dict[str, str] = field(default_factory=dict)   # link-text slug -> note slug

    def orphans(self) -> List[str]:
        """Notes with no incoming and no outgoing links."""
        return sorted(s for s, n in self.notes.items() if not n.links and not n.backlinks)

    def broken_links(self) -> List[tuple]:
        """(source, target) pairs where target doesn't exist."""
        out = []
        for n in self.notes.values():
            for t in n.links:
                if t not in self.notes:
                    out.append((n.slug, t))
        return sorted(out)


def build_from_files(files: Dict[str, str]) -> Garden:
    """files: {filename: markdown}. Returns a Garden with backlinks resolved.

    A `[[Wiki Link]]` resolves to a note whose *title* OR filename slugifies to
    the same value (so `[[Home]]` finds a `# Home` note saved as index.md), with
    the filename slug taking precedence on a collision.
    """
    notes: Dict[str, Note] = {}
    raw_links: Dict[str, List[str]] = {}
    resolve: Dict[str, str] = {}
    for name, text in files.items():
        slug = slugify(Path(name).stem)
        title = extract_title(text, Path(name).stem)
        notes[slug] = Note(slug=slug, title=title, body=text)
        raw_links[slug] = extract_links(text)
        resolve[slug] = slug                       # filename slug (authoritative)
        resolve.setdefault(slugify(title), slug)   # title slug (if not taken)

    # resolve each note's link-text slugs to real note slugs (deduped, in order)
    for slug, note in notes.items():
        seen: set = set()
        for t in raw_links[slug]:
            r = resolve.get(t, t)
            if r not in seen:
                seen.add(r)
                note.links.append(r)

    # backlinks
    for n in notes.values():
        for target in n.links:
            if target in notes and n.slug not in notes[target].backlinks:
                notes[target].backlinks.append(n.slug)
    for n in notes.values():
        n.backlinks.sort()
    return Garden(notes, resolve)


def build_garden(folder: str) -> Garden:
    files = {p.name: p.read_text(encoding="utf-8") for p in Path(folder).glob("*.md")}
    return build_from_files(files)
