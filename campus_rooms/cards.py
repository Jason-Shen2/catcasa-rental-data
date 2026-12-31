"""Render data charts using the same aggregates and translations as the HTML. macOS."""
import json,subprocess,tempfile
from pathlib import Path
from .model import OUT,HERE,LANG as LABELS,money,money_gap,BY_ID

def panels():
    values=[BY_ID[key]['rings'][band]['median']for key in ('lyon','poggi')for band in ('inner','outer')]
    assert values==[625,545,650,730]
    for k,t in LABELS.items():
        labels=[t['key'],t['kicker'],t['date'],t['inner'],t['outer'],t['gap']]
        labels.extend(money(k,n)for n in values)
        labels.extend(money_gap(k,values[i+1]-values[i])for i in [0,2])
        yield dict(key=k,font=int(k=='zh'),series=values,labels=labels)

def draw(check=False):
    base=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert base.count("right-left-2")==1
    base=base.replace("right-left-2","right-left-11")
    OUT.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as directory:
        d=Path(directory)
        drawing=d/'chart.swift'
        drawing.write_text(base+(HERE/'chart.swift').read_text())
        subprocess.run(['swift',str(drawing),directory],check=True,input=json.dumps(list(panels())).encode())
        data={k:(d/(k+'.png')).read_bytes() for k in LABELS}
        assert len(set(data.values()))==len(LABELS)
        for k,v in data.items():
            f=OUT/('rents-'+k+'.png')
            if check:assert v==f.read_bytes()
            else:f.write_bytes(v)
    print('Checked' if check else 'Rendered',len(LABELS),'charts')

if __name__=='__main__':
    import sys
    draw('--check' in sys.argv)
