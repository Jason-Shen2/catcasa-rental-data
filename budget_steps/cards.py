"""Optional macOS chart build. Each release includes the rendered figures."""
from pathlib import Path
import subprocess, tempfile, json, sys
from .model import HERE,tags,out
from .build import cardtext as chart
EAST={'zh-hant':2,'ja':8,'ko':9}
def render(check=False):
    assert __debug__
    base=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert base.count('right-left-2')==1
    code=base.replace('right-left-2','right-left-16')+(HERE/'chart.swift').read_text()
    with tempfile.TemporaryDirectory()as d:
        tmp=Path(d)
        swift=tmp/'chart.swift'
        swift.write_text(code)
        (tmp/'values.json').write_text(json.dumps([[t,str(EAST.get(t,0)),*chart(t)] for t in tags],ensure_ascii=False))
        subprocess.run(['swift',str(swift),str(tmp)],check=True)
        for t in tags:
            f='example-'+t+'.png'
            raw=(tmp/f).read_bytes()
            assert raw.startswith(b'\x89PNG\r\n\x1a\n') and int.from_bytes(raw[16:20],'big')==1200 and int.from_bytes(raw[20:24],'big')==630
            if check:assert raw==(out/f).read_bytes(),t
            else:(out/f).write_bytes(raw)
        return len(tags)
if __name__=='__main__':print('Charts',render('--check'in sys.argv))
