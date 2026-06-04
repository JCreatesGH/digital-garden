from garden.build import build_from_files


def files():
    return {
        "index.md": "# Home\nlink to [[Zettelkasten]] and [[Backlinks]]",
        "zettelkasten.md": "# Zettelkasten\nsee [[Backlinks]]",
        "backlinks.md": "# Backlinks\nthe end",
        "lonely.md": "# Lonely\nno links here",
    }


def test_backlinks_resolved():
    g = build_from_files(files())
    assert sorted(g.notes["backlinks"].backlinks) == ["index", "zettelkasten"]
    assert g.notes["zettelkasten"].backlinks == ["index"]


def test_forward_links():
    g = build_from_files(files())
    assert g.notes["index"].links == ["zettelkasten", "backlinks"]


def test_orphans():
    g = build_from_files(files())
    assert g.orphans() == ["lonely"]


def test_broken_links_detected():
    g = build_from_files({"a.md": "# A\npoints to [[Ghost Note]]"})
    assert g.broken_links() == [("a", "ghost-note")]
