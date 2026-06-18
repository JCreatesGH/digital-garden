from garden.markdown import render_markdown


def test_renders_real_markdown_not_raw():
    html = render_markdown("# Title\n\n- one\n- two\n\n**bold** and `code`")
    assert "<h1>Title</h1>" in html
    assert "<li>one</li>" in html
    assert "<strong>bold</strong>" in html
    assert "<code>code</code>" in html


def test_escapes_html_injection():
    html = render_markdown("<script>alert(1)</script>")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_wikilinks_become_anchors():
    html = render_markdown("see [[Some Page|here]]", resolve={"some-page": "some-page"})
    assert '<a class="wikilink" href="some-page.html">here</a>' in html


def test_broken_wikilinks_are_marked():
    html = render_markdown("see [[Ghost]]", resolve={"index": "index"})
    assert 'class="wikilink broken"' in html
    # a known link is not marked broken
    assert 'class="wikilink broken"' not in render_markdown("[[Index]]", resolve={"index": "index"})


def test_wikilink_resolves_to_real_note_slug():
    # [[Home]] (slug "home") resolves to the note saved as index.html
    html = render_markdown("[[Home]]", resolve={"home": "index"})
    assert 'href="index.html"' in html and "broken" not in html


def test_markdown_inside_code_stays_literal():
    assert render_markdown("`[[X]] **y**`") == "<p><code>[[X]] **y**</code></p>"
