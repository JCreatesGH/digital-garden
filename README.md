# digital-garden

[![CI](https://github.com/JCreatesGH/digital-garden/actions/workflows/ci.yml/badge.svg)](https://github.com/JCreatesGH/digital-garden/actions)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Turn a folder of interlinked Markdown notes into a static **wiki** — with automatic **backlinks**, a link **graph**, and orphan/broken-link detection. Use `[[Wiki Links]]` and let the tool wire everything together. Zero dependencies.

![screenshot](assets/screenshot.png)

## Install

```bash
pip install garden-md
```

## Build a site (CLI)

```bash
garden notes/ -o site/          # writes site/<slug>.html + site/graph.json
garden notes/ -o site/ --check  # also exit 1 if any [[links]] are broken (CI gate)
# garden: wrote 12 pages + graph.json to site/
#   orphans (1): scratch
#   broken links (1): ideas→todo-app
```

## Use it as a library

```python
from garden import build_garden, render_page, render_graph_json

g = build_garden("notes/")                 # reads notes/*.md
for slug, note in g.notes.items():
    open(f"site/{slug}.html", "w").write(render_page(note, g))
open("site/graph.json", "w").write(render_graph_json(g))   # feed any graph viewer

print("orphans:", g.orphans())             # notes with no links in or out
print("broken:", g.broken_links())         # [[links]] to notes that don't exist
```

## What you get

- **Real Markdown rendering** — headings, lists, blockquotes, code, and emphasis are rendered to HTML (and the input is escaped, so a note can't inject script into your site).
- **`[[Wiki Links]]` resolved by title *or* filename** — `[[Home]]` finds the `# Home` note even if it's saved as `index.md`; `[[Target|Alias]]` works too. Links to missing notes are styled as **broken**.
- **Backlinks** — every page lists which notes link *to* it, computed across the whole vault.
- **Graph JSON** — nodes (sized by degree) and edges, ready for D3/vis.js/Cytoscape.
- **Health checks** — find orphan notes and dangling links before you publish (`--check` fails CI).

## Why the design is testable

The link engine works on a `{filename: markdown}` dict (`build_from_files`), so the graph/backlink logic is unit-tested without touching the filesystem; `build_garden(folder)` is the thin I/O wrapper.

## Development

```bash
pip install -e .[dev] && python -m pytest -q   # 20 tests
```

## License

MIT
