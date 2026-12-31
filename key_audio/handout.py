"""A two-page A4 listening sheet. Run with ReportLab and the system fonts on macOS."""
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.graphics.barcode import qrencoder as qr
from .model import *
import sys

W,H=A4
L=38
R=W-L
ink='#242342'
text='#2d3146'
secondary='#494c67'
rust='#893220'
yellow='#ffbe57'
line='#b6b4c1'
haze='#f6f4ee'
serif='GeorgiaTitle'
for key,f,i in [('Book','Avenir Next',5),('Bold','Avenir Next',0)]:
    fm.registerFont(TTFont(key,f'/System/Library/Fonts/{f}.ttc',subfontIndex=i))
fm.registerFont(TTFont(serif,'/System/Library/Fonts/Supplemental/Georgia Bold.ttf'))
def length(t,f,s):return fm.stringWidth(t,f,s)
def printline(x,y,t,face='Book',size=11,col=text,limit=0):
    w=length(t,face,size)
    assert x>=L-1 and x+w<=R+1 and 14<y<H-17,(t,x,y,w)
    if limit:assert w<=limit,(t,w,limit)
    c.setFont(face,size)
    c.setFillColor(HexColor(col))
    c.drawString(x,H-y,t)
    return x+w
def right(x,y,t,face='Book',size=10,col=secondary):
    printline(x-length(t,face,size),y,t,face,size,col)
def paragraphs(x,y,width,copy,face='Book',size=11,leading=15,col=text):
    current=''
    count=0
    for word in copy.split():
        v=(current+' '+word).strip()
        if length(v,face,size)>width:
            printline(x,y,current,face,size,col,width)
            y+=leading
            count+=1
            current=word
        else:current=v
    if current:
        printline(x,y,current,face,size,col,width)
        count+=1
    return count
def box(x,y,w,height,color):
    c.setFillColor(HexColor(color))
    c.rect(x,H-y-height,w,height,stroke=0,fill=1)
def link(url,x,y,w,h):c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def qrmark(url,x,y,s):
    mat=qr.QRCode(None,qr.QRErrorCorrectLevel.M)
    mat.addData(url);mat.make()
    n=mat.getModuleCount();r=s/(n+8)
    c.setFillColor(HexColor(ink))
    p=c.beginPath()
    for row in range(n):
        for col in range(n):
            if mat.isDark(row,col):p.rect(x+(4+col)*r,H-y-(5+row)*r,r+.025,r+.025)
    c.drawPath(p,stroke=0,fill=1,fillMode=1)
    link(url,x,y,s,s)
def common(side,label,title):
    c.bookmarkPage(side)
    c.addOutlineEntry(label,side)
    printline(L,42,'CatCasa','Bold',15,ink)
    printline(117,41,'ENGLISH LISTENING    /    STUDENT HOUSING','Bold',9,rust)
    right(R,41,'01   /   02'if side=='sheet'else'02   /   02','Bold',10,ink)
    box(L,54,R-L,1.4,ink)
    printline(L,80,label.upper(),'Bold',10,rust)
    printline(L,117,title,serif,29,ink,R-L-91)
    qrmark(URL,R-79,58,79)
    box(L,H-63,R-L,.9,ink)
    printline(L,H-44,URL,'Bold',9.6,ink)
    link(URL,L,H-55,346,15)
    right(R,H-44,'Open the audio','Bold',9.4,rust)
    link(URL+'keys-at-eight.mp3',R-90,H-56,90,18)
    printline(L,H-28,'Fictional residence and check-in rules. The recording uses a synthetic English voice.','Book',9,secondary)

def worksheet():
    common('sheet','Student sheet   /   01:03','Collecting your keys')
    assert paragraphs(L,151,R-L,'Jo welcomes a group of students to Linden Court in Milan. Read the notes first. Listen once and write one word or a number in each gap. Keep plurals.',size=11.6,leading=16)<=2
    y=195
    for a,b,title in RANGES:
        box(L,y,R-L,26,haze)
        box(L,y,5,26,yellow)
        printline(L+15,y+17.5,title,'Bold',12,ink)
        right(R-10,y+17,f'{a+1:02d} – {b:02d}','Bold',9.7,secondary)
        y+=29
        for j in range(a,b):
            q=QUESTIONS[j]
            printline(L+6,y+22,f'{j+1:02d}','Bold',10,rust)
            x=printline(L+34,y+22,q['before'],'Book',11.5,text)
            tail=(' '+q['after']if q['after']else'')+'.'
            w=min(R-x-13-length(tail,'Book',11.5),148)
            assert w>=94,(j,w)
            box(x+4,y+23,w,.86,ink)
            printline(x+w+6,y+22,tail,'Book',11.5,text)
            y+=31
        y+=8
    assert y<=663
    box(L,671,R-L,3,ink)
    printline(L,696,'Write to the person handing over your keys','Bold',12.2,ink)
    assert paragraphs(L,714,R-L,'Your train gets in at 9:15 p.m. Ask where to meet and whether late collection costs extra.',size=10.7)==1
    for t in [742,767]:box(L,t,R-L,.65,line)
    c.showPage()
def answersheet():
    common('answers','Teacher copy   /   10 points','Answers and transcript')
    printline(L,148,'Allow one point per gap. Ignore capital letters. Use the times to replay a clue.','Book',10.6,text)
    y=164
    for i,q in enumerate(QUESTIONS,1):
        box(L,y,R-L,.5,line)
        printline(L+2,y+15,f'{i:02d}','Bold',9.2,rust)
        printline(L+23,y+15,answers(q),'Bold',10.6,ink,76)
        printline(L+105,y+15,clock(ranges(q)[0]),'Bold',9.8,rust,31)
        link(URL+'#why-'+str(i),L+101,y+1,35,19)
        rows=paragraphs(L+144,y+15,R-L-144-2,english(q),size=9.7,leading=12)
        assert rows<=2
        y+=23+12*(rows-1)
    assert y<470,y
    y+=4
    box(L,y,R-L,2,ink)
    printline(L,y+24,'What Jo says',serif,16,ink)
    y+=43
    for j in range(1,5):
        section=[t for t in LINES if t['chapter']==j]
        printline(L,y,clock(section[0]['start']),'Bold',9.8,rust)
        count=paragraphs(L+41,y,R-L-41,' '.join(t['text']for t in section),size=10.8,leading=14.3)
        y+=count*14.3+7
    assert y<=682,y
    box(L,674,R-L,32,haze)
    printline(L+8,688,'Ask the class','Bold',10.2,rust)
    assert paragraphs(L+92,687,R-L-100,'Which service is free? Jo mentions the lockers. The recording leaves the cost of a late key handover open.',size=9.75,leading=12)<=2
    box(L,718,R-L,1,ink)
    printline(L,737,'One possible message','Bold',10.9,rust)
    assert paragraphs(L,752,R-L,'My train gets in at 9:15 p.m. on Saturday. Which entrance should I use, and is there a charge for collecting the key that late?',size=10,leading=13)<=2
    c.showPage()
if __name__=='__main__':
    check=verify()
    assert check
    c=canvas.Canvas(sys.argv[1],pagesize=A4,invariant=1,pageCompression=1)
    c.setTitle('Collecting your keys | Student housing listening practice')
    c.setAuthor('CatCasa')
    c.setCreator('CatCasa')
    c.setSubject('Ten gap-fill questions, original audio, teaching notes and transcript.')
    worksheet()
    answersheet()
    c.save()
