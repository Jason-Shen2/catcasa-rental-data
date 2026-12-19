from pathlib import Path
from collections import Counter
from csv import DictReader,writer
from hashlib import sha256
root=Path(__file__).resolve().parent
input_file=root.parent / "docs" / "paris" / "paris-line-pairs.csv"
assert sha256(input_file.read_bytes()).hexdigest()=="5a26255c1fcf38047f29968623a1e19de092ab39a917e624c334966aeaf17b82"
def load():
    t={}
    with input_file.open(encoding="utf-8",newline="") as f:
        for r in DictReader(f):
            if not r["line_a"].startswith("M") or not r["line_b"].startswith("M"): continue
            if r["ceiling_eur"]!="2000" or r["walk_limit_min"]=="all": continue
            assert (r["sample_ads"], r["within_budget"], r["date_utc"])==("8","5","2026-12-18")
            a,b,i,u=[int(r[k]) for k in ("hits_a","hits_b","both","distinct_ids")]
            assert a+b-i==u<=5 and 0<=i<=min(a,b)
            p=(r["line_a"],r["line_b"])
            m=int(r["walk_limit_min"])
            assert m not in t.setdefault(p,{})
            t[p][m]=(a,b,i,u)
    assert len(t)==120 and len(set(x for p in t for x in p))==16
    assert len(set(frozenset(p) for p in t))==120
    counts={}
    for first,last in zip((5,10,15,20),(10,15,20,25)):
        counts[first,last]=Counter()
        for by_time in t.values():
            a,b,i,u=by_time[first]
            aa,bb,ii,uu=by_time[last]
            assert aa>=a and bb>=b and ii>=i and uu>=u
            if aa+bb>a+b: counts[first,last][uu-u]+=1
            else: assert uu==u
    assert counts[10,15]=={0:18,1:33,2:12,3:2}
    return t,counts
if __name__=="__main__":
    t,counts=load()
    with (root/"7-7bis.csv").open("w", encoding="utf-8", newline="") as f:
        out=writer(f,lineterminator="\n")
        out.writerow(["minutes_max","ligne_7_seule","deux_lignes","ligne_7bis_seule","annonces_distinctes"])
        for m,(a,b,i,u) in sorted(t["M7","M7bis"].items()):
            out.writerow([m,a-i,i,b-i,u])
    with (root/"120-paires.csv").open("w", encoding="utf-8", newline="") as f:
        out=writer(f,lineterminator="\n")
        out.writerow(["ligne_a","ligne_b","somme_a_b_10min","somme_a_b_15min","distinctes_10min","distinctes_15min","gain_somme","gain_distinctes"])
        for (a,b),by_time in t.items():
            c,d,_,u=by_time[10]
            cc,dd,_,uu=by_time[15]
            out.writerow([a,b,c+d,cc+dd,u,uu,cc+dd-c-d,uu-u])
    for step,s in counts.items():
        print(step,sum(s.values()),dict(sorted(s.items())))
