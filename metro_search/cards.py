"""Render the 650 € table as three original 1200×630 static charts."""
from pathlib import Path
import tempfile,json,subprocess
from .data import HERE,OUT,COPY,COUNTS,LINES

def chart_data():
    r=COUNTS['650']
    cols=sorted(((r['M1+'+line]-r['M1'],line) for line in LINES[1:]),reverse=True)
    nums,ids=zip(*cols)
    assert nums==(132,111,76,44)
    for tag,t in COPY.items():
        assert len(t['image'])==6
        yield dict(tag=tag,words=t['image'],ids=ids,values=nums)

def main():
    shared=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert shared.count("right-left-2")==1
    shared=shared.replace("right-left-2","right-left-((right-left)>200 ? 18 : 2)")
    with tempfile.TemporaryDirectory() as temp:
        file=Path(temp)/'chart.swift'
        file.write_text(shared+(HERE/'chart.swift').read_text())
        subprocess.run(['swift',str(file),temp],input=json.dumps(list(chart_data()),ensure_ascii=False).encode(),check=True)
        for tag in COPY:
            (OUT/('after-m1-'+tag+'.png')).write_bytes((Path(temp)/(tag+'.png')).read_bytes())
if __name__=='__main__':main()
