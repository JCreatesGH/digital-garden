"""garden: turn a folder of interlinked Markdown into a wiki with backlinks + graph."""
from .links import slugify, extract_links, extract_title
from .build import Note, build_garden, Garden
from .render import render_page, render_graph_json
__all__ = ["slugify", "extract_links", "extract_title", "Note", "build_garden",
           "Garden", "render_page", "render_graph_json"]
__version__ = "0.1.0"
