"""Original illustrative prices only. All input and output money is integer cents."""
from datetime import date
from csv import writer
from pathlib import Path

DOCS=Path(__file__).resolve().parent/'docs'
DAY='2027-01-01'
EDITED=DAY+'T08:01:00Z'
MONTHS=(720,720,800,800,960,1140,1380,1580,960,800,720,720)
ANNUAL={**{f'm{i}':x for i,x in enumerate(MONTHS,1)},
        'fixed':930,'extra':2,'nightA':55,'nightB':38,'depositA':600,'depositB':1250}
MOVING={'startA':'2027-05-04','startB':'2027-05-12','end':'2027-07-01',
        'rentA':1510,'rentB':1170,'nightly':36,'once':30,'depositA':600,'depositB':800}
DATES=('startA','startB','end')
SAMPLE='fictional_example_v2'

def cents(v):
    return {k:x if k in (*DATES,'extra') else x*100 for k,x in v.items()}

def annual(v):
    first=sum(v[f'm{i}']for i in range(1,13))
    second=v['fixed']*12
    a=first+v['extra']*v['nightA']
    b=second+v['extra']*v['nightB']
    return dict(rentA=first,rentB=second,extraA=a-first,extraB=b-second,
                totalA=a,totalB=b,gap=a-b,cap=(a-(b-second))//12,
                dayA=v['m1']+v['depositA'],dayB=v['fixed']+v['depositB'],
                paidA=a+v['depositA'],paidB=b+v['depositB'])

def moving(v):
    first,second,end=(date.fromisoformat(v[key])for key in DATES)
    if not first<second<end:raise ValueError('Check the dates')
    nights=(second-first).days
    a=v['rentA']
    extra=nights*v['nightly']+v['once']
    b=v['rentB']+extra
    return dict(nights=nights,stayA=(end-first).days,stayB=(end-second).days,
                rentA=a,rentB=v['rentB'],extraA=0,extraB=extra,totalA=a,totalB=b,gap=a-b,
                cap=(a-v['rentB']-v['once'])//nights,
                paidA=a+v['depositA'],paidB=b+v['depositB'])

def decimals(x):
    return ('-'if x<0 else '')+f'{abs(x)//100}.{abs(x)%100:02d}'

def sheet(folder,file,names,rows):
    with (folder/file).open('w',encoding='utf-8',newline='')as f:
        w=writer(f,lineterminator='\n')
        w.writerow(['basis',*names])
        for row in rows:
            assert len(row)==len(names)
            w.writerow([SAMPLE,*row])

def build():
    folder=DOCS/'ostuni'
    arr=cents(ANNUAL)
    a=annual(arr)
    assert a['gap']==17400 and a['cap']==94450
    sheet(folder,'canoni-2027.csv',['month','variable_eur','flat_eur','variable_minus_flat_eur'],
          [[f'2027-{i:02d}',decimals(x*100),decimals(arr['fixed']),decimals(x*100-arr['fixed'])]
           for i,x in enumerate(MONTHS,1)])
    sheet(folder,'annual-costs.csv',['plan','rent_12_months_eur','extra_nights','extra_per_night_eur',
          'refundable_deposit_eur','first_payment_eur','spent_after_refund_eur','paid_before_refund_eur'],
          [[k,decimals(a['rent'+k]),arr['extra'],decimals(arr['night'+k]),decimals(arr['deposit'+k]),
            decimals(a['day'+k]),decimals(a['total'+k]),decimals(a['paid'+k])] for k in ('A','B')])
    folder=DOCS/'valencia-dates'
    data=cents(MOVING)
    result=moving(data)
    assert result['gap']==2200 and result['cap']==3875
    sheet(folder,'rent.csv',['plan','lease_start','common_checkout','lease_nights','written_total_eur',
          'refundable_deposit_eur','bridge_nights','bridge_per_night_eur','bridge_once_eur','spent_eur','paid_before_refund_eur'],
          [[k,data['start'+k],data['end'],result['stay'+k],decimals(data['rent'+k]),decimals(data['deposit'+k]),
            result['nights']if k=='B'else 0,decimals(data['nightly']if k=='B'else 0),
            decimals(data['once']if k=='B'else 0),decimals(result['total'+k]),decimals(result['paid'+k])]
           for k in ('A','B')])
    # The historical download paths now serve clearly identified, synthetic worksheets.
    sheet(folder,'minimum.csv',['plan','lease_start','checkout_exclusive','lease_nights','ask_in_writing'],
          [[k,data['start'+k],data['end'],result['stay'+k],'confirm_dates_and_minimum_stay']for k in ('A','B')])
    nights=[0,2000,3000,3600,3874,3875,3876,4000,5000,6000,8000]
    rows=[]
    for per in nights:
        case=moving(dict(data,nightly=per))
        rows.append([case['nights'],decimals(per),decimals(data['once']),decimals(case['totalA']),
                     decimals(case['totalB']),decimals(case['gap']),decimals(case['cap'])])
    sheet(folder,'moves.csv',['bridge_nights','nightly_eur','fixed_eur','cost_a_eur','cost_b_eur',
                              'saving_if_later_eur','maximum_nightly_eur'],rows)

if __name__=='__main__':build()
