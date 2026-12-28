"""Reproduce the CatCasa selection of Istat's 2025 capacity table. Offline by default."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

SOURCE = 'https://esploradati.istat.it/SDMXWS/rest/data/IT1,122_54_DF_DCSC_TUR_1,1.0/A..NUM_EST+BEDS.N.ALL+DWELLINGS......?startPeriod=2025&endPeriod=2025'
METHOD = 'https://esploradati.istat.it/RefMeta/template/GenericMetadataTemplate.html?BaseUrlMDA=https%3A%2F%2Fesploradati.istat.it%2FMETADATA_API&lang=it&metadataSetId=MS_ISTAT_TOPMETA2&nodeId=DW&reportId=DCSC_TUR_C1'
TERMS = 'https://www.istat.it/note-legali/'
LICENCE = 'https://creativecommons.org/licenses/by/4.0/'
FORMAT = 'application/vnd.sdmx.data+csv;version=1.0.0;labels=both'
DIGEST = 'bfa43055ae546861f3fa9c807b3e5fe49ba1efed895b203d2667e9b7b7d004b4'
FLOW = 'IT1:122_54_DF_DCSC_TUR_1(1.0)'
MISSING = '-: the instance does not exist or any case has not occurred'
PAIR = (('NUM_EST', 'DWELLINGS'), ('NUM_EST', 'ALL'), ('BEDS', 'DWELLINGS'), ('BEDS', 'ALL'))
HEAD = ('istat_code','municipality_2025','area_code_2025','area_2025','holiday_establishments',
        'all_establishments','holiday_bed_places','all_bed_places','holiday_status','all_status')
OUT = Path(__file__).resolve().parent.parent/'docs'/'italy-stays'
OBS = '2026-12-28'
AREA_FIX = {'IT108':'ITC4','IT109':'ITE3','IT110':'ITF4','IT111':'ITG2','ITD10':'ITDA','ITD20':'ITDA'}
# Use Istat's own provincial labels, including 2025 geography.
def subset(blob):
    if sha256(blob).hexdigest()!=DIGEST:
        raise ValueError('The source has changed. Inspect revisions separately from this snapshot.')
    table=csv.reader(StringIO(blob.decode('utf-8-sig'), newline=''))
    assert [k.split(':')[0] for k in next(table)[:15]] == [
        'DATAFLOW','FREQ','REF_AREA','DATA_TYPE','ADJUSTMENT','TYPE_ACCOMMODATION',
        'ECON_ACTIVITY_NACE_2007','COUNTRY_RES_GUESTS','LOCALITY_TYPE','URBANIZ_DEGREE',
        'COASTAL_AREA','SIZE_BY_NUMBER_ROOMS','TIME_PERIOD','OBS_VALUE','OBS_STATUS']
    data=defaultdict(dict)
    names={}
    count=0
    for r in table:
        count+=1
        assert len(r)==30 and not any(r[15:]) and r[0]==FLOW
        assert r[1]=='A: annual' and r[4]=='N: raw data' and r[12]=='2025'
        assert [x.split(':')[0] for x in r[7:12]]==['NAP','ALL','ALL','ALL','TOT']
        k, name = r[2].split(': ',1)
        assert name==names.setdefault(k,name) and name.strip()==name and name[0] not in '=+-@'
        key=(r[3].split(':')[0],r[5].split(':')[0])
        assert key in PAIR and key not in data[k]
        assert r[6].split(':')[0]==('552_553' if key[1]=='DWELLINGS' else '551_553')
        if r[14]:
            assert r[14]==MISSING and not r[13]
            val=None
        else:
            assert re.fullmatch('[1-9][0-9]*',r[13])
            val=int(r[13])
        data[k][key]=val
    assert count==32124 and all(set(d)==set(PAIR) for d in data.values())
    values={k:tuple(d[cols] for cols in PAIR) for k,d in data.items()}
    for h,a,b,t in values.values():
        assert (h is None)==(b is None) and (t is None)==(a is None)
        assert h is None or (a and h<=a and b<=t and b>=h)
        assert a is None or (a<=t)
    towns=sorted(k for k in names if re.fullmatch('[0-9]{6}',k))
    areas=sorted(k for k in names if len(k)==5 and k.startswith('IT'))
    assert (len(towns),len(areas))==(7896,107)
    def total(keys):
        # Reconcile only published observations. Retain the dash in each source row.
        return tuple(sum(values[k][j] for k in keys if values[k][j] is not None) for j in range(4))
    group=defaultdict(list)
    for k in towns:group[k[:3]].append(k)
    lookup={}
    for p,keys in sorted(group.items()):
        numbers=total(keys)
        possible=[i for i in areas if values[i]==numbers]
        assert len(possible)==1
        lookup[p]=possible[0]
    assert len(lookup)==len(set(lookup.values()))==len(areas)
    parents=defaultdict(list)
    for code in areas:parents[AREA_FIX.get(code,code[:4])].append(code)
    assert len(parents)==20
    for reg,units in parents.items():
        assert total(units)==values[reg]
    assert total(towns)==total(areas)==total(list(parents))==values['IT']==(625369,738751,3275706,7687036)
    assert (values['059009'],values['059014'],values['074012'])==(
        (801,1007,3700,7725),(360,435,1829,4472),(2372,2473,12600,20613))
    assert len({(names[k],lookup[k[:3]]) for k in towns})==len(towns)
    csv_data=StringIO(newline='')
    out=csv.writer(csv_data,lineterminator='\n')
    out.writerow(HEAD)
    status=Counter()
    for k in towns:
        code=lookup[k[:3]]
        h,a,b,t=values[k]
        status['all_marked' if a is None else 'holiday_marked' if h is None else 'complete']+=1
        out.writerow((k,names[k],code,names[code],h,a,b,t,'-' if h is None else '', '-' if a is None else ''))
    assert status=={'complete':6973,'holiday_marked':473,'all_marked':450}
    raw=csv_data.getvalue().encode()
    info={
        'source':'Istat · Capacità degli esercizi ricettivi per tipo di esercizio · dati comunali',
        'publisher':'Istituto nazionale di statistica (Istat)', 'year':2025, 'accessed':OBS,
        'licence_of_istat_observations':LICENCE,'source_terms':TERMS, 'source_metadata':METHOD,
        'source_query':SOURCE,'accept':FORMAT,'source_sha256':DIGEST, 'source_observations':count,
        'summary':'CatCasa selected and pivoted published municipal counts, kept the Istat dash in status fields and attached the 2025 area labels. The article calculates two separate shares.',
        'limit':'Gross annual capacity, including seasonal establishments. No booking, occupancy, price, or current availability information. The DWELLINGS coverage changed in 2025.',
        'units':['municipal establishments','municipal bed places'],
        'geography':'2025 municipality codes. Treat the first field as a six-character string.',
        'scope':'DWELLINGS includes business and non-business management in 2025. ALL covers all accommodation types.',
        'municipalities':len(towns),'area_checks':len(areas),'regional_checks':len(parents),
        'status':dict(status),'dash':'Istat marks a phenomenon that does not exist or did not occur. Values are left blank, never divided by a missing denominator.',
        'published_country_counts':dict(zip(HEAD[4:8],values['IT'])),
        'data_file':'istat-2025.csv','sha256':sha256(raw).hexdigest(),'bytes':len(raw)}
    return raw,(json.dumps(info,ensure_ascii=False,indent=2)+'\n').encode()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('csv',type=Path,help='The full Istat SDMX-CSV file from the documented query')
    p.add_argument('--write',action='store_true',help='Produce the two derived files after all checks pass')
    args=p.parse_args()
    csv_raw,meta=subset(args.csv.read_bytes())
    for key,content in [('istat-2025.csv',csv_raw),('source.json',meta)]:
        if args.write:
            OUT.mkdir(parents=True,exist_ok=True)
            (OUT/key).write_bytes(content)
        assert (OUT/key).read_bytes()==content
    print(json.dumps(json.loads(meta)['status']))
