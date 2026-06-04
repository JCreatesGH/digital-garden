from garden.build import build_from_files
from garden.render import render_page, render_graph_json
import json


def g():
    return build_from_files({
        "index.md": "# Home\ngo to [[Zettelkasten]]",
        "zettelkasten.md": "# Zettelkasten\nback to [[Home]]",
    })


def test_page_has_backlinks_section():
    garden = g()
    html = render_page(garden.notes["zettelkasten"], garden)
    assert "Linked from (1)" in html
    assert 'href="index.html"' in html
    assert 'class="wikilink"' in html


def test_graph_json_nodes_and_edges():
    data = json.loads(render_graph_json(g()))
    ids = {n["id"] for n in data["nodes"]}
    assert ids == {"index", "zettelkasten"}
    assert {"source": "index", "target": "zettelkasten"} in data["edges"]
