"""Add link previews to the freshly rendered pages. Python 3.9+, no network."""
import json
import re
import struct
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINK = {
    "de": "Diagramm", "en": "Download chart", "es": "Descargar gráfico",
    "fr": "Télécharger le graphique", "it": "Scarica il grafico",
    "ja": "グラフを保存", "pt": "Descarregar gráfico", "zh": "下载图表"
}


def as_text(row, item):
    label, number, *total = row
    lang = item["lang"]
    if total:
        value = f"{number}/{total[0]}"
    else:
        value = str(number)
        if lang in ("de", "es", "fr", "it", "pt"):
            value = value.replace(".", ",")
        if item["unit"] == "€":
            value = ("€" + value) if lang in ("en", "zh") else (value + " €")
        elif item["unit"]:
            value += item["unit"]
    return label + " " + value


def alt_text(item):
    lang = item["lang"]
    title = item["heading"].replace("\n", "" if lang in ("zh", "ja") else " ")
    sep = "。 " if lang in ("zh", "ja") else ". "
    intro = item["section"] + " · " + title.rstrip(".。")
    if title.endswith(("?", "？")):
        intro += " "
    else:
        intro += sep
    return intro + item["metric"] + sep + sep.join(as_text(r, item) for r in item["rows"]) + sep + item["date"]


def publish(docs, base):
    charts = json.loads((HERE / "charts.json").read_text(encoding="utf-8"))
    filenames = set()
    for key, item in charts.items():
        if not re.fullmatch("[a-z0-9-]+(?:/[a-z0-9-]+)?", key):
            raise ValueError(key)
        path = docs / (key + ".html")
        file = key.replace("/", "-") + ".png"
        pic = docs / "charts" / file
        url = base + "charts/" + file
        relative = "../" * key.count("/") + "charts/" + file
        alt = escape(alt_text(item), quote=True)
        assert len(alt) <= 400 and file not in filenames
        filenames.add(file)
        with pic.open("rb") as f:
            header = f.read(24)
        assert header[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", header[16:]) == (1200, 630)
        assert pic.stat().st_size < 1_000_000
        text = path.read_text(encoding="utf-8")
        lang = re.search(r'<html[^>]+lang="([^"]+)"', text)[1].split("-")[0]
        assert lang == item["lang"], (key, lang)
        if key in ("metro/index", "metro/it", "metro/zh"):
            # The 17 Dec chart stays with its source table. The current renderer
            # supplies a dated social preview and an additional PNG download.
            assert f'href="{relative}" download' in text
            assert f'property="og:image" content="{base}metro/after-m1-{lang}.png"' in text
            continue
        assert 'name="twitter:' not in text and "data-chart" not in text
        text = text.replace(f'<meta property="og:image" content="{base}metro/catcasa.png">', "")
        assert 'property="og:image' not in text
        extra = [
            f'<meta property="og:image" content="{url}">',
            '<meta property="og:image:type" content="image/png">',
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            f'<meta property="og:image:alt" content="{alt}">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:image" content="{url}">',
            f'<meta name="twitter:image:alt" content="{alt}">',
        ]
        if 'property="og:site_name"' not in text:
            extra.append('<meta property="og:site_name" content="CatCasa Rental Data">')
        assert text.count("</head>") == 1
        text = text.replace("</head>", "\n".join(extra) + "\n</head>")
        # Keep the original JSON text, including escaped script boundaries.
        marker = '<script type="application/ld+json">'
        assert text.count(marker) == 1
        before, rest = text.split(marker)
        raw, after = rest.split("</script>", 1)
        schema = json.loads(raw)
        assert raw.startswith("{") and "image" not in schema and schema["url"].startswith(base)
        raw = '{"image":' + json.dumps(url) + ',' + raw[1:]
        assert json.loads(raw) == dict(schema, image=url)
        text = before + marker + raw + "</script>" + after
        link = f'<a href="{relative}" data-chart download>{LINK[lang]} (PNG)</a>'
        start = text.index("<a ", text.index("<footer>"))
        assert start < text.index("</footer>")
        text = text[:start] + link + "\n" + text[start:]
        path.write_text(text, encoding="utf-8")
    assert filenames == {p.name for p in (docs / "charts").glob("*.png")}
    print(f"Attached {len(charts)} language-matched PNG charts.")
