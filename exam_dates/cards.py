"""Draw one calendar bar chart per language using the same rows as the public table."""
from pathlib import Path
import json, tempfile, subprocess
from .build import text, data
from .model import ROOT, HERE, OUT, EDITIONS, START, path

def charts():
    for tag in EDITIONS:
        t=text(tag)
        row=next(x for x in data(tag,t) if x['id']==START[tag])
        yield dict(tag=tag,lang={'ja':8,'ko':9,'zh-hant':2}.get(tag,0),
                   name=row['institution'],city=row['name'],scope=row['programme'],
                   label=t['profile'],number=t['numbers'].format(n=row['nights']),
                   left=t['classes'],right=t['exams'],first=row['classLabel'],last=row['examLabel'],
                   before=t['before'],during=t['during'],caption=t['chart'],wait=row['before'],exam=row['during'])

def main():
    shared=(ROOT/'term_budget/chart.swift').read_text(encoding='utf8').split('// Build aggregate comparison charts')[0]
    with tempfile.TemporaryDirectory() as d:
        source=Path(d)/'chart.swift'
        source.write_text(shared+(HERE/'chart.swift').read_text(encoding='utf8'),encoding='utf8')
        subprocess.run(['swift',str(source),d],input=json.dumps(list(charts()),ensure_ascii=False).encode('utf8'),check=True)
        for tag in EDITIONS:
            folder=OUT/path(tag)
            folder.mkdir(exist_ok=True,parents=True)
            (folder/'calendar.png').write_bytes((Path(d)/(tag+'.png')).read_bytes())
if __name__=='__main__':
    main()
