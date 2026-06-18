import json

from garden.cli import main


def write_notes(d, files):
    for name, text in files.items():
        (d / name).write_text(text)


def test_builds_site(tmp_path, capsys):
    notes = tmp_path / "notes"
    notes.mkdir()
    write_notes(notes, {
        "index.md": "# Home\ngo to [[Zettelkasten]]",
        "zettelkasten.md": "# Zettelkasten\nback to [[Home]]",
    })
    out = tmp_path / "site"
    assert main([str(notes), "-o", str(out)]) == 0
    assert (out / "index.html").exists()
    assert (out / "zettelkasten.html").exists()
    data = json.loads((out / "graph.json").read_text())
    assert {n["id"] for n in data["nodes"]} == {"index", "zettelkasten"}
    assert "wrote 2 pages" in capsys.readouterr().out


def test_check_exits_1_on_broken_links(tmp_path, capsys):
    notes = tmp_path / "notes"
    notes.mkdir()
    write_notes(notes, {"a.md": "# A\nlinks to [[Nowhere]]"})
    out = tmp_path / "site"
    assert main([str(notes), "-o", str(out), "--check"]) == 1
    assert "broken links" in capsys.readouterr().out


def test_not_a_directory_returns_2(tmp_path, capsys):
    assert main([str(tmp_path / "missing"), "-o", str(tmp_path / "s")]) == 2
    assert "garden:" in capsys.readouterr().err
