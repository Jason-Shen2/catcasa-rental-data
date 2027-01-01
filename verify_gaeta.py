"""Reproduce a fictional calendar locally and verify all 78 full-month stays."""
import calendar
import csv
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent / 'docs' / 'gaeta'
BASIS = 'fictional_example_v2'
MONTHS = (690,690,740,790,950,1250,1680,1900,1070,820,730,740)
FLAT = 1000
YEAR = 2027
ARRIVAL = date(2027,6,20)
DEPARTURE = date(2027,8,1)
def edge(i):
    return date(YEAR+i//12,1+i%12,1)
def stamp(i):
    return edge(i).isoformat()[:7]
def covered(i,j,start=ARRIVAL,end=DEPARTURE):
    """0-based inclusive months, exclusive checkout date."""
    return edge(i)<=start<end<=edge(j+1)
def nights(i,j):
    return (edge(j+1)-edge(i)).days

def generate(folder=HERE):
    with (folder/'monthly.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('basis month comparison_eur rent_eur'.split())
        for i,value in enumerate(MONTHS):
            writer.writerow([BASIS,stamp(i),FLAT,value])
    with (folder/'periods.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('basis first_month last_month full_months flat_eur calendar_eur difference_eur nights checkout_exclusive need_from need_until_exclusive fits'.split())
        for i in range(12):
            for j in range(i,12):
                full=j+1-i
                rent=sum(MONTHS[i:j+1])
                flat=FLAT*full
                writer.writerow([BASIS,stamp(i),stamp(j),full,flat,rent,rent-flat,nights(i,j),
                                 edge(j+1),ARRIVAL,DEPARTURE,int(covered(i,j))])
def read_rows(path):
    with path.open(newline='',encoding='utf-8')as src:
        return list(csv.reader(src))
def verify(folder=HERE):
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    head,*rates=read_rows(folder/'monthly.csv')
    assert head=='basis month comparison_eur rent_eur'.split()
    assert len(rates)==12
    amounts=[]
    for m,(basis,ym,reference,v) in enumerate(rates,1):
        assert (basis,ym,reference)==('fictional_example_v2',f'2027-{m:02d}','1000')
        assert int(v)==MONTHS[m-1]
        amounts.append(int(v))
    head,*rows=read_rows(folder/'periods.csv')
    assert head=='basis first_month last_month full_months flat_eur calendar_eur difference_eur nights checkout_exclusive need_from need_until_exclusive fits'.split()
    assert len(rows)==78
    data={}
    for basis,f,t,length,flat,rent,diff,duration,leave,arrival,departure,ok in rows:
        assert (basis,arrival,departure)==('fictional_example_v2','2027-06-20','2027-08-01')
        assert (f,t) not in data and f<=t
        data[f,t]=(int(length),int(flat),int(rent),int(diff),int(duration),leave,int(ok))
    over=fits=0
    for i in range(12):
        running=days=0
        for j in range(i,12):
            running+=amounts[j]
            days+=calendar.monthrange(2027,j+1)[1]
            length=j+1-i
            flat=length*1000
            end='2028-01-01'if j==11 else f'2027-{j+2:02d}-01'
            ok=(i<=5 and j>=6)
            over+=running>flat
            fits+=ok
            assert data[rates[i][1],rates[j][1]]==(length,flat,running,running-flat,days,end,int(ok))
    assert (over,fits)==(49,36) and sum(amounts)==12050
    assert data['2027-05','2027-07']==(3,3000,3880,880,92,'2027-08-01',1)
    assert data['2027-06','2027-08']==(3,3000,4830,1830,92,'2027-09-01',1)
    assert covered(4,6) and not covered(4,6,end=date(2027,8,2)) and covered(5,7,end=date(2027,8,2))
    return amounts
if __name__=='__main__':
    verify()
    print('12 fictional monthly rents and 78 stays verified, including checkout boundaries.')
