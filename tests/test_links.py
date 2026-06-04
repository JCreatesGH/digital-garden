from garden.links import slugify, extract_links, extract_title, render_links_to_html


def test_slugify():
    assert slugify("My Note Title!") == "my-note-title"
    assert slugify("  ") == "untitled"


def test_extract_links_dedupe_and_alias():
    md = "See [[Foo Bar]] and [[Foo Bar]] and [[Target|Nice Label]]."
    assert extract_links(md) == ["foo-bar", "target"]


def test_extract_title_fallback():
    assert extract_title("# Real Title\nbody", "x") == "Real Title"
    assert extract_title("no heading", "fallback") == "fallback"


def test_render_links_to_html():
    html = render_links_to_html("go to [[Some Page|here]]")
    assert '<a class="wikilink" href="some-page.html">here</a>' in html
