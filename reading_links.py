"""Contextual links to CatCasa guides and the public city table."""
from html import escape
import json
from pathlib import Path

REFERENCES = json.loads(Path(__file__).with_name("reading_links.json").read_text(encoding="utf-8"))


def reading_link(key):
    r = REFERENCES[key]
    if not r["url"].startswith("https://catcasa.io/"):
        raise ValueError("Expected a public CatCasa reference")
    href, lang, label = (escape(r[k]) for k in ("url", "lang", "label"))
    return (f'<p class="cc-reading-link">{escape(r["before"])}'
            f'<a href="{href}" hreflang="{lang}">{label}</a>'
            f'{escape(r["after"])}</p>')
