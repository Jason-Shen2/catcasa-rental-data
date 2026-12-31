"""One measured 3 × 4 m room in an 8 × 8 m home. Regeneration on macOS only."""
import json, subprocess, tempfile
from pathlib import Path
from .model import DATA, HERE, OUT, TAGS

def panels():
    for k in TAGS:
        t=DATA[k]
        assert 3*4==12 and 8*8==64
        yield dict(key=k,font={'zh':1,'zh-hant':2,'ja':8,'ko':9}.get(k,0),
                   labels=[t['card'],t['plan'],t['home'],t['bed'],t['questions']['area'][1]])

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
