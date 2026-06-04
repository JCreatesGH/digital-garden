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
    """files: {filename: markdown}. Returns a Garden with backlinks resolved."""
    notes: Dict[str, Note] = {}
    for name, text in files.items():
        slug = slugify(Path(name).stem)
        notes[slug] = Note(slug=slug, title=extract_title(text, Path(name).stem),
                            body=text, links=extract_links(text))
    # resolve backlinks
    for n in notes.values():
        for target in n.links:
            if target in notes and n.slug not in notes[target].backlinks:
                notes[target].backlinks.append(n.slug)
    for n in notes.values():
        n.backlinks.sort()
    return Garden(notes)


def build_garden(folder: str) -> Garden:
    files = {p.name: p.read_text(encoding="utf-8") for p in Path(folder).glob("*.md")}
    return build_from_files(files)
