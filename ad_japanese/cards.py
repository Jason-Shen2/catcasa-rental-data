"""Recreate the two cost curves on macOS. Run from the project root."""
import json, subprocess, tempfile
from pathlib import Path
from .build import HERE, OUT, TAGS, pair

def panels():
    for k in TAGS:
        d=json.loads((HERE/'lang'/f'{k}.json').read_bytes())
        yield dict(key=k,font={'zh':1,'zh-hant':2,'ja':8,'ko':9}.get(k,0),
            words=[d['line'],d['headline'],d['bill'][6],d['bill'][5]],
            values=[pair(m*1000) for m in range(13)])

def draw(check=False):
    prefix=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert prefix.count('right-left-2')==1
    prefix=prefix.replace('right-left-2','right-left-12')
    OUT.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        tool=d/'panel.swift'
        tool.write_text(prefix+(HERE/'chart.swift').read_text())
        subprocess.run(['swift',str(tool),td],check=True,input=json.dumps(list(panels())).encode())
        data={k:(d/(k+'.png')).read_bytes() for k in TAGS}
        assert len(set(data.values()))==len(TAGS)
        for k,byte in data.items():
            file=OUT/(k+'.png')
            if check:assert byte==file.read_bytes()
            else:file.write_bytes(byte)
    print('Checked' if check else 'Rendered',len(TAGS),'charts')
if __name__=='__main__':
    import sys
    draw('--check' in sys.argv)
