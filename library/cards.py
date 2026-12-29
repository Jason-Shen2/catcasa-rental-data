"""Render twelve data charts with the shared CoreText primitives. PNGs are checked in."""
import subprocess, tempfile, json
from pathlib import Path
from .model import EDITIONS, OUT, ROOT, HERE, path, atlas
from .build import text, reader_data, default_row

def cards():
    rows=atlas()
    for tag in EDITIONS:
        t=text(tag)
        r=default_row(tag,reader_data(tag,t,rows))
        assert not r['equal'] and 0 < r['mark'] < 100
        yield dict(tag=tag,lang=8 if tag=='ja' else 9 if tag=='ko' else 2 if tag=='zh-hant' else 0,
                   stat=t['stat'],city=r['label'],unit=t['types'][r['unit']],country=t['countries'][r['country']],
                   count=t['count']+' · '+r['count'],median=t['median'],lower=t['lower'],upper=t['upper'],
                   prices=r['prices'],mark=r['mark'],label=t['block'])

def main():
    primitives=(ROOT/'term_budget/chart.swift').read_text(encoding='utf8').split('// Build aggregate comparison charts')[0]
    drawing=(HERE/'chart.swift').read_text(encoding='utf8')
    with tempfile.TemporaryDirectory()as cache:
        f=Path(cache)/'render.swift'
        f.write_text(primitives+drawing,encoding='utf8')
        payload=json.dumps(list(cards()),ensure_ascii=False).encode('utf8')
        subprocess.run(['swift',str(f),cache],input=payload,check=True)
        for tag in EDITIONS:
            folder=OUT/path(tag)
            folder.mkdir(exist_ok=True,parents=True)
            (folder/'rent.png').write_bytes((Path(cache)/f'{tag}.png').read_bytes())

if __name__=='__main__':
    main()
