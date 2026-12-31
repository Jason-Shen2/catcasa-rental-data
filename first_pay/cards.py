"""Localized, text-measured social charts. Requires Swift on macOS only for regeneration."""
from .model import DATA, HERE, OUT, TAGS, example, money, RTL, VISITING, publication
import json, subprocess, tempfile
from pathlib import Path

def panels():
    for i,key in enumerate(TAGS):
        data = DATA[key]
        r = example(key)
        assert 0 < r["peak"] <= r["late"]
        yield dict(key=key, rtl=key in RTL, stamp=("catcasa.io" if key in VISITING else "catcasa.io   /   "+publication(key)[:10].replace("-","·")), font={"zh":1,"zh-hant":2,"ja":8,"ko":9}.get(key,0),
                   labels=[data["brand"],data["h1"],data["peak"],money(key,r["peak"]),
                           data["late"],money(key,r["late"]),data["case"]],
                   ratio=r["peak"]/r["late"])

def draw(check=False):
    base = (HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert base.count("right-left-2") == 1
    base = base.replace('right-left-2','right-left-18')
    OUT.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        drawing = d/"chart.swift"
        drawing.write_text(base+(HERE/'chart.swift').read_text())
        proc = subprocess.run(["swift",str(drawing),directory],check=True,input=json.dumps(list(panels())).encode())
        for tag in TAGS:
            data = (d/(tag+'.png')).read_bytes()
            final = OUT/(tag+'.png')
            if check:
                assert data==final.read_bytes()
            else:
                final.write_bytes(data)

if __name__=="__main__":
    import sys
    draw('--check' in sys.argv)
