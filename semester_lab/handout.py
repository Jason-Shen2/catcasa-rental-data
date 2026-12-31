"""Typeset a classroom workbook with eight two-sided A4 sheets. Run on macOS with ReportLab."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode import qrencoder as qr
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from .model import *
import sys,json,re
fontdir=Path('/System/Library/Fonts')
for key,f,i in [('Main','Avenir Next',5),('Bold','Avenir Next',0),('Han','STHeiti Light',1),('HanBold','STHeiti Medium',1)]:
    fm.registerFont(TTFont(key,str(fontdir/(f+'.ttc')),subfontIndex=i))
paper='#FFFFFF';dark='#112E33';teal='#075F54';ember='#A03920';line='#B5C9C4';quiet='#3B575A';saffron='#FFCB44'
W,H=A4
margin=31.5
content=W-margin*2
gutter=23.5
cw=(content-gutter)/2
top,footer=120.0,793.0
rowH=(footer-top)/4
saved=[]
def clean(t):
    return t.replace('\u202f',' ').replace('\u00a0',' ').replace('→',' / ').replace('　',' ')
def logofont(bold,cjk):
    return ('HanBold' if bold else 'Han')if cjk else ('Bold'if bold else 'Main')
def wide(t):return bool(re.search('[\u3000-\u9fff\uff00-\uffff]',t))
def width(t,s,f):return fm.stringWidth(t,f,s)
def wrap(t,maxw,s,f,cjk):
    tokens=re.findall(r'[0-9]+(?:[,\.][0-9]+)*(?:円|ユーロ|泊|件|月|日|か月|欧元|日元|晚|条|个月)?|[A-Za-z]+[0-9]*|.',t)if cjk else re.findall(r'\S+|\s+',t)
    lines=[];q=''
    for token in tokens:
        if q and width(q+token,s,f)>maxw:
            if token.isspace():lines.append(q.strip());q='';continue
            if token in '。、「」？！）】、，？%€¥' or q[-1]in '（「【':
                k=q.rsplit(' ',1)[-1]if not cjk else q[-1]
                carry=q[:-len(k)].rstrip()
                if carry:lines.append(carry);q=k
                else:lines.append(q);q=''
            else:
                lines.append(q.strip())
                q=''
        q+=token
    if q.strip():lines.append(q.strip())
    return lines
def rule(x,y,xx,colour=line,weight=.55):
    c.setLineWidth(weight);c.setStrokeColor(HexColor(colour))
    c.line(x,H-y,xx,H-y)
def label(t,x,y,maxw,size=10.5,normal=dark,bold=False,align=0,minsize=None,han=None):
    t=clean(t)
    f=logofont(bold,wide(t) if han is None else han)
    assert all(ord(v)in fm.getFont(f).face.charToGlyph for v in t),(f,t)
    w=width(t,size,f)
    if w>maxw: size*=maxw/w;w=maxw
    assert size>=(minsize or 8.9)-.01,(t,size,maxw)
    left=x-w*align
    assert left>=margin-1 and left+w<=W-margin+1 and 0<y<H-margin+6,(t,x,y,w)
    c.setFillColor(HexColor(normal));c.setFont(f,size)
    c.drawString(left,H-y,t)
    return w
def lines(t,x,y,maxw,maxh,size=10.4,colour=dark,bold=False,minsize=9.35):
    t=clean(t)
    han=wide(t)
    f=logofont(bold,han)
    while True:
        text=wrap(t,maxw,size,f,han)
        if len(text)*size*1.29<=maxh:break
        size-=.1
        assert size>=minsize-.01,(size,maxh,len(text),t)
    assert ''.join(''.join(text).split())==''.join(t.split())
    for part in text:
        label(part,x,y+size,maxw,size,colour,bold,minsize=size-.01,han=han)
        y+=size*1.29
    return y,size
def link(url,x,y,w,h):
    c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def qrmark(url,x,y,s):
    mat=qr.QRCode(None,qr.QRErrorCorrectLevel.M)
    mat.addData(url);mat.make()
    n=mat.getModuleCount();r=s/(n+8)
    c.setFillColor(HexColor(dark))
    p=c.beginPath()
    for row in range(n):
        for col in range(n):
            if mat.isDark(row,col):
                p.rect(x+(4+col)*r,H-y-(5+row)*r,r+.025,r+.025)
    c.drawPath(p,stroke=0,fill=1,fillMode=1)
    link(url,x,y,s,s)
def panel(l,i,x,y,answer):
    w=words[l];txt=w['rows'][i];case=tables[i];col=ember if answer else teal
    rule(x,y,x+cw,line,.7)
    city=w['labels'][i];time=clock(times[i]);unit=case['unit']
    value=amount(l,case['choices'][case['ok']],unit)if answer else time
    span=label(value,x+cw,y+16,109,11.4,col,True,1,minsize=9.0)
    label(f'{i+1:02d}   '+city,x,y+16,cw-14-span,11.65,dark,True,minsize=10)
    link(origin(l)+'#'+case['slug'],x,y+2,cw,19)
    if answer:
        label(case['formula'],x,y+35,cw,10.6,teal,True,minsize=9.05)
        spoken=words[case['lang']]['rows'][i][-1]
        second=wrap(clean(spoken),cw-10,9.8,logofont(False,wide(spoken)),wide(spoken))
        h2=len(second)*9.8*1.29
        low,f=lines(txt[2],x,y+41,cw,rowH-62-h2,10.2,dark,minsize=9.1)
        py=low+7
        z,f2=lines(spoken,x+10,py,cw-10,h2+.01,9.8,teal,False,9.2)
        c.setStrokeColor(HexColor(saffron));c.setLineWidth(2.4);c.line(x+1.6,H-py-1,x+1.6,H-z)
        assert z<=y+rowH-8
        return [round(f,2),round(f2,2),round(y+rowH-z,2)]
    by=y+rowH-18
    hh,s=lines(txt[0],x,y+23,cw,32,11.7,teal,True,9.8)
    z,f=lines(txt[1],x,hh+4,cw,by-hh-18,10.4,dark,minsize=9.1)
    for j,n in enumerate(case['choices']):
        u=x+j*cw/3
        c.setStrokeColor(HexColor(quiet));c.setLineWidth(.76);c.circle(u+4.5,H-by+3.4,4.05,fill=0,stroke=1)
        label(amount(l,n,unit),u+14,by,cw/3-16,10.1,dark,True,minsize=9.0)
    assert z<by-13
    return [round(s,2),round(f,2),round(by-z-10,2)]
def draw(l,idx,answer):
    w=words[l];colour=ember if answer else teal
    page=2*idx+int(answer)+1
    url=origin(l)
    tag=l+'-'+str(page)
    c.bookmarkPage(tag)
    c.addOutlineEntry(name[l]+'  /  '+(w['handout'][2]if answer else w['workbook']),tag,level=0,closed=False)
    rule(margin,22,W-margin,colour,3.4)
    label('CatCasa',margin,43,78,15.2,dark,True)
    mark=w['workbook']
    label(mark+'   /   '+name[l],margin+71,42,content-147,10.8,colour,True)
    title=w['title'] if not answer else w['handout'][2]+'   ·   '+w['ask']
    label(title,margin,70,content-86,21.8,dark,True,minsize=15.1)
    note=w['note'] if not answer else w['handout'][3]
    _,fs=lines(note,margin,76,content-87,39,9.95,quiet,minsize=9.15)
    qrmark(url,W-margin-73,30,73)
    label('05:13',W-margin-36.5,112,65,9.7,colour,True,.5)
    blocks=[panel(l,i,margin+(i%2)*(cw+gutter),top+(i//2)*rowH,answer)for i in range(8)]
    rule(margin,footer,W-margin,dark,1)
    label(url,margin,footer+16,content-139,9.5,teal,False)
    link(url,margin,footer+5,content-139,16)
    label(f'2026-12-31     {page:02d} / 16',W-margin,footer+16,130,9.4,dark,True,1)
    saved.append({'lang':l,'side':'answer'if answer else 'questions','number':page,'headerSize':round(fs,2),'sizesAndGaps':blocks})
    c.showPage()
def build(dest):
    global c
    assert __debug__
    check()
    c=canvas.Canvas(str(dest),pagesize=A4,pageCompression=1,invariant=1)
    c.setTitle('Student rent in eight cities | CatCasa')
    c.setAuthor('CatCasa')
    c.setCreator('CatCasa')
    c.setSubject('Eight classroom worksheets with worked solutions and local-language questions')
    c.setKeywords('student housing, rent, semester, accommodation, calculations')
    for idx,l in enumerate(name):
        draw(l,idx,False);draw(l,idx,True)
    c.save()
    assert len(saved)==16
    return saved
if __name__=='__main__':print(json.dumps(build(Path(sys.argv[1])),indent=2))
