"""Optional macOS regeneration. These labels and bars use integer outputs from model.py."""
from .model import *
import tempfile, subprocess

def labels(k):
    w=words[k]
    v=cases['generic']
    charges=(35000,0)
    limits=[compute(dict(v,kept=t))['ceiling'] for t in charges]
    tag=["Example","假设报价","Esempio","Ejemplo","Exemplo","Exemple","Beispiel","Rekenvoorbeeld","計算例"][list(name).index(k)]
    lines=[tag+'   /   '+w['generic'],w['ceiling']]
    for retained,cap in zip(charges,limits):
        lines.extend([w['kept']+'   €'+str(retained//100),'€'+str(cap//100)])
    lines.append(w['heading'])
    return lines,limits[0]/limits[1]

def draw(check=False):
    base=(root.parent/'term_budget/chart.swift').read_text().split('// Build aggregate comparison charts')[0]
    assert base.count("right-left-2")==1
    base=base.replace('right-left-2','right-left-18')
    body=(root.parent/'first_pay/chart.swift').read_text()
    # Keep the same chart scales and text bounds used by the first-pay calendar.
    body=body.replace('0x143a36','0x0b2542').replace('0xbdead4','0xace4d2').replace('0x32564e','0x324c65')
    body=body.replace('from:60,to:653','from:60,to:853').replace('from:714,to:1140','from:890,to:1140')
    out.mkdir(parents=True,exist_ok=True)
    panels=[]
    for k in words:
        lines,ratio=labels(k)
        panels.append(dict(key=k,rtl=False,font={'zh':1,'ja':8}.get(k,0),stamp='catcasa.io',labels=lines,ratio=ratio))
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        (temp/'make.swift').write_text(base+body)
        subprocess.run(['swift',str(temp/'make.swift'),str(temp)],input=json.dumps(panels).encode(),check=True)
        for k in words:
            buf=(temp/(k+'.png')).read_bytes()
            target=out/(k+'.png')
            if check:assert target.read_bytes()==buf
            else:target.write_bytes(buf)
if __name__=='__main__':
    import sys
    draw('--check' in sys.argv)
