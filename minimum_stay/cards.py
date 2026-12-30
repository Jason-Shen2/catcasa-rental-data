"""Generate localized data charts from the same table as the web comparison."""
from pathlib import Path
import tempfile,json,subprocess
from .model import HERE,OUT,EDITIONS,areas,start,path,figures,message,cap_label,format_num

def chart_data():
    for tag in EDITIONS:
        first,_,m,cap=start(tag)
        r=areas(tag)[first]
        t=message(tag)
        result=figures(r['v'],cap,m)
        yield dict(tag=tag,lang={'ja':8,'ko':9,'zh-hant':2}.get(tag,0),
            city=r['n'],unit=r['unit'],title=t['compare'],cap=t['cap']+'  '+cap_label(tag,cap),
            months=t['units'],period=m,counts=result['full'],within=result['within'],
            label=t['within'],qualify=t['passed'],note=t['adnote'],
            base=format_num(tag,result['within']),subset=format_num(tag,result['passed']))

def main():
    shared=(HERE.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    # Keep extra padding for changes in kerning when fitting bilingual labels.
    assert shared.count("right-left-2")==1
    shared=shared.replace("right-left-2","right-left-((right-left)>200 ? 18 : 2)")
    with tempfile.TemporaryDirectory() as temp:
        file=Path(temp)/'chart.swift'
        file.write_text(shared+(HERE/'chart.swift').read_text())
        subprocess.run(['swift',str(file),temp],input=json.dumps(list(chart_data()),ensure_ascii=False).encode(),check=True)
        for tag in EDITIONS:
            folder=OUT/path(tag)
            folder.mkdir(exist_ok=True,parents=True)
            (folder/'minimum.png').write_bytes((Path(temp)/(tag+'.png')).read_bytes())
if __name__=='__main__':main()
