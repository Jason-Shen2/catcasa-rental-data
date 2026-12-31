"""Render data charts using the same aggregates and translations as the HTML. macOS."""
import json,subprocess,tempfile
from pathlib import Path
from .model import HERE,OUT,LABELS,example,label

def panels():
    for k,t in LABELS.items():
        e=example(k)
        r=e['group']
        yield dict(key=k,font={'zh':1,'zh-hant':2,'ja':8,'ko':9}.get(k,0),
                   series=[e['before'],e['after'],r['n']],
                   labels=[label(k,r),t['figure'],t['gross'],t['after'],'≤ '+e['gross'],'≤ '+e['net']])

def draw(check=False):
    base=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert base.count("right-left-2")==1
    base=base.replace("right-left-2","right-left-22")
    OUT.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as directory:
        d=Path(directory)
        drawing=d/'chart.swift'
        drawing.write_text(base+(HERE/'chart.swift').read_text())
        subprocess.run(['swift',str(drawing),directory],check=True,input=json.dumps(list(panels())).encode())
        data={k:(d/(k+'.png')).read_bytes() for k in LABELS}
        assert len(set(data.values()))==len(LABELS)
        for k,v in data.items():
            f=OUT/(k+'.png')
            if check:assert v==f.read_bytes()
            else:f.write_bytes(v)
    print('Checked' if check else 'Rendered',len(LABELS),'charts')

if __name__=='__main__':
    import sys
    draw('--check' in sys.argv)
