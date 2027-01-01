"""Render each language's five vs six month data label from the verified transition counts."""
from pathlib import Path
import subprocess, tempfile, json, sys
from .model import HERE,words,fmt,change,out,period
EAST={'zh-hant':2,'ja':8,'ko':9}
def chart(t):
    w=words[t]
    n,both,only5,only6,neither=change['all',3]
    return [w['pairtitle'],w['all'],w['sample']+'  '+fmt(t,n),w['start']+'   '+period(3),
            w['five'],fmt(t,only5),w['six'],fmt(t,only6),w['both'],fmt(t,both),
            w['neither'],fmt(t,neither),w['date']+'   2027-01-01',w['leave']+'   '+period(8),w['leave']+'   '+period(9)]
def alt(t):
    p=chart(t)
    return ' · '.join(p[:4]+[p[i]+' '+p[i+1] for i in (4,6,8,10)]+[p[12]])
def render(check=False):
    assert __debug__
    base=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert base.count('right-left-2')==1
    code=base.replace('right-left-2','right-left-16')+(HERE/'chart.swift').read_text()
    with tempfile.TemporaryDirectory()as d:
        tmp=Path(d)
        swift=tmp/'chart.swift'
        swift.write_text(code)
        (tmp/'values.json').write_text(json.dumps([[t,str(EAST.get(t,0)),*chart(t)] for t in words],ensure_ascii=False))
        subprocess.run(['swift',str(swift),str(tmp)],check=True)
        for t in words:
            f='spring-'+t+'.png'
            raw=(tmp/f).read_bytes()
            assert raw.startswith(b'\x89PNG\r\n\x1a\n') and int.from_bytes(raw[16:20],'big')==1200 and int.from_bytes(raw[20:24],'big')==630
            if check:assert raw==(out/f).read_bytes(),t
            else:(out/f).write_bytes(raw)
        return len(words)
if __name__=='__main__':print('Charts',render('--check'in sys.argv))
