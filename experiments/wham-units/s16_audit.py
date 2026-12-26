"""Reconcile frozen S4-S15 tables and write the retrospective S16 draw audit."""
from pathlib import Path
import csv
import hashlib
import json

ROOT=Path(__file__).resolve().parent
DIGESTS={
    "4": "27036b0c2edf5d0077d4f241e555d444afe133e3eef810ba897c6891ab09ee61",
    "5": "c82e6c63e3b7dffa4c064baf268ceb22847f5718a360ed7e0b1f1d1fd8e41759",
    "6": "e9d3850a4b5addac2bd547bcf33dbee05a2704ea8a9a82549d0432c6c89360d2",
    "7": "2d1fcbd84459a38b794914b580803e4b34b07841bc4d96c3f7c07c71b4858d7c",
    "9": "601abd1b53b440a25bd426fc51b55025d944dbdc76c5493541d6c0c7b8485896",
    "10": "46fc9b52a14013e921d256422fa73a2b3c5631087413419362684718b36b43d6",
    "11": "a7f638d65e8e96da2c7d8722ff42ad98755274a3d48f800e49c40bfedc305b87",
    "12": "3c65cfd3de82bc42ab0934cea4c63fbd34c5ef910583a4c7e5e03d9854daf864",
    "13": "e3a83ec0523c647c597a59581b32cd719c20c04f990ae0d3d1170a905957fb79",
    "14": "5e43aa2000a77ac2a7d15eb8fee6b18681e0d307602a3f61d0f03109de284910",
    "15": "8b306a53c8179ed7949e81570ba268fb75f693b35a6ad38dbf9df654415ffcf4"
}
SUFFIX=('','_B','_early')
ALL=('H','D','U','V','HL','DL','P')


def require(ok,why):
    if not ok:
        raise ValueError(why)


def read(i):
    with (ROOT/f's{i}-table.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    result={(int(r['draw']),r['case'],r['arm']):r for r in rows}
    require(len(rows)==len(result),'duplicate rows')
    return result


def earlier():
    a,b,c=map(read,[10,11,12])
    require(len(a)==393 and len(b)==336 and len(c)==648,'early coverage')
    require({k for k in a if k[0]>=19}==set(b),'S11 reuse')
    require(all(all(a[k][name]==b[k][name] for name in ('called','length','starts','prominence'))
                for k in b),'changed S10 proposal')
    def gain(i,key):
        x=b[i,key,'H']
        return float(x['phase'])-float(x['phase_ref'])
    nums=[sum(int(a[i,k,'H']['called']) for i in range(19,35))
          for k in ('repeat','smooth','shuffle','noise')]
    paired=sum(gain(i,'smooth')>gain(i,'shuffle')+1e-12 for i in range(19,35))
    high=sum(x['case']=='smooth' and x['called']=='1' and x['arm']=='H' and
             float(x['axis'])>.5*float(x['prominence'])+1e-12 for x in b.values())
    hits=[sum(int(c[i,'binary',arm]['recovery']) for i in range(24)) for arm in 'HDP']
    sat=sum(int(c[i,'saturated','P']['called']) for i in range(24))
    require(nums==[11,12,3,0] and paired==16 and high==8,'S10 or S11')
    require(hits==[0,0,24] and sat==20,'S12')
    print('Verified S10 calls, S11 identity and phase, S12 recovery and saturation')


def masks(n,table,i,a):
    def at(c,k,arm=a):
        return table[i,c,arm][k]
    def tracking(c):
        r=float(at(c,'r'))
        return r>=.5 and r-float(at(c,'r',a+'L'))>=.2
    def outcomes(s):
        if n==13:
            b='binary'+s
            signed=at(b,'called')=='1' and float(at(b,'accuracy'))>=.9 and float(at(b,'f1'))>=.8
            return tracking(b),signed
        if n==14:
            sharp='sharp'+s
            return float(at(sharp,'auc'))>=.8, (float(at(sharp,'f1'))>=.8 and not at('broad'+s,'picks'))
        f,r='forward'+s,'reverse'+s
        return float(at(f,'score'))>float(at(r,'score')), (at(f,'localized')=='1' and at(r,'called')=='0')
    values=list(zip(*(outcomes(s) for s in SUFFIX)))
    marks=[''.join('1' if x else '0' for x in v) for v in values]
    extra=''
    if n==13:
        signals=['binary'+s for s in SUFFIX]+['phase'+s for s in SUFFIX]+['saturated','shuffle']
        extra=str(int(all(tracking(k) for k in signals)))
    return dict(study=f'S{n}',draw=i,arm=a,signal=marks[0],strong=marks[1],eight=extra)


def audit(n):
    table=read(n)
    ids=set(range(24) if n==13 else range(19,43))
    arms=('H','D') if n==13 else ALL
    rows=[masks(n,table,i,a) for i in sorted(ids) for a in arms]
    def sets(a,k):
        return [{r['draw'] for r in rows if r['arm']==a and r[k][j]=='1'} for j in range(3)]
    counts={}
    paired={}
    for k in ('signal','strong'):
        both={}
        for a in arms:
            ss=sets(a,k)
            both[a]=set.intersection(*ss)
            counts.setdefault(a,{})[k]=list(map(len,ss))+[len(both[a]),len(set.union(*ss))]
            if n==13:
                counts[a]['eight']=sum(int(r['eight']) for r in rows if r['arm']==a)
        for a in (('D',) if n==13 else ('D','HL','U')):
            h,other=both['H'],both[a]
            paired.setdefault(a,{})[k]=[len(h&other),len(h-other),len(other-h),len(ids-h-other)]
    return rows,counts,paired


def main():
    for n,expected in DIGESTS.items():
        path=ROOT/f's{n}-table.csv'
        require(hashlib.sha256(path.read_bytes()).hexdigest()==expected,'wrong table S'+n)
    import s16_early
    earlier()
    rows,counts,paired=[],{},{}
    for n in (13,14,15):
        k=f'S{n}'
        data,counts[k],paired[k]=audit(n)
        rows.extend(data)
    require(len(rows)==384,'audit size')
    table=ROOT/'s16-draws.csv'
    out=ROOT/'s16-summary.json'
    require(not table.exists() and not out.exists(),'existing audit')
    with table.open('x',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    summary=dict(counts=counts,paired=paired,table_sha256=hashlib.sha256(table.read_bytes()).hexdigest())
    with out.open('x',encoding='utf8') as f:
        json.dump(summary,f,indent=2,allow_nan=False)
    print('S16 draw audit complete')


if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT))
    main()
