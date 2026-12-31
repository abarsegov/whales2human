"""FL161. How much could an overlap audit change eligibility for #4916?"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from hashlib import sha1
from pathlib import Path
from types import ModuleType
import sys

S = 10000000
NAMES = ['strict','allow target contact','also history','also anchor','also other starts',
         'ignore quality','A only 30s','A only unlimited']


@dataclass(frozen=True)
class Entry:
    day: str
    rec: str
    line: int
    count: int
    change: int
    target: int | None

    @property
    def cell(self):
        return self.day,self.rec,self.count,abs(self.change)


def baseline(code,csv):
    src = code.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()=='8e0ed9d2dda2d564fdec284d08853c353586f83c'
    p = ModuleType('count')
    exec(compile(src,'score.py','exec'),p.__dict__)
    secs = p.read(csv)
    obs,audit = p.cases(secs)
    tab,_ = p.evaluate(obs,audit)
    assert len(audit)==795 and tab['flow']==dict(anchor_conflict_or_incomplete=403,
        short_history=240,history_conflict_or_incomplete=114,censored_first_start=11,
        B_equal=14,other_role=6,no_listed_start=7)
    assert len(obs)==27 and tab['groups']==7 and tab['excerpts']==12
    assert tab['scores']==27 and tab['movable']==tab['nonzero']==tab['baseline']==tab['updated']==0
    assert tab['verdict']=='unresolved'
    print('parent',len(audit),'issued',len(obs)+11,'flow',sorted(tab['flow'].items()))
    print('parent scores groups excerpts nonzero movable losses',len(obs),7,12,0,0,0,0)
    return p,secs,obs,audit


def complete(row,end):
    return (row.role>0 and row.count>=2 and len(row.marks)==row.count and
            row.marks[-1]<=end and all(t-s>=150000 for s,t in zip(row.marks,row.marks[1:])))


def contact(row,rows,end):
    # row itself is complete. For every possible intersecting row find
    # an actually visible mark no earlier than the interval's left edge.
    return any(z.line!=row.line and z.start<=row.marks[-1] and
               any(row.start<=m<=end for m in z.marks) for z in rows)


def independent(p,secs,level):
    evidence = []
    audit = []
    for rec,rows in sorted(secs.items()):
        day = p.GROUP_OF[rec[:6]]
        for a in rows:
            if a.role<=1:
                continue
            start = a.start
            issued = a.marks[-1]+S//10
            left = start-30*S
            def add(*args):
                audit.append((rec,a.line,*args))
            h = [z for z in rows if z.start<start and (level==7 or z.start>=left)]
            aa = [z for z in h if z.role==a.role]
            bb = [z for z in h if z.role==1]
            if level>=6:
                if aa:
                    evidence.append(Entry(day,rec,a.line,a.count,a.count-aa[-1].count,None))
                continue
            if ((level<5 and not complete(a,issued)) or (level<3 and contact(a,rows,issued))
                or (level<4 and any(z.line!=a.line and start<=z.start<=issued for z in rows))):
                add('anchor_conflict_or_incomplete')
                continue
            if len(bb)<2 or not aa:
                add('short_history')
                continue
            prev = [aa[-1],*bb[-2:]]
            if level<5 and any(not complete(z,start-1) or
                               (level<2 and contact(z,rows,start-1)) for z in prev):
                add('history_conflict_or_incomplete')
                continue
            first = [z for z in rows if issued<z.start<=issued+5*S]
            cat,y,line = 'no_listed_start',0,None
            if first:
                row = first[0]
                line = row.line
                if level<5 and (not complete(row,10**30) or (level==0 and contact(row,rows,10**30))):
                    add('censored_first_start',line)
                    continue
                if row.role==1:
                    y = int(row.count>bb[-1].count)-int(row.count<bb[-1].count)
                    cat = {0:'B_equal',1:'B_up',-1:'B_down'}[y]
                else:
                    cat = 'other_role'
            add(cat,line)
            evidence.append(Entry(day,rec,a.line,a.count,a.count-aa[-1].count,y))
    return evidence,audit


def summarize(rows):
    index = defaultdict(list)
    for r in rows:
        index[r.cell].append(r)
    mixed = [ls for ls in index.values() if len({r.change for r in ls})>1]
    moved = {r for ls in mixed for r in ls}
    direct = {r for r in rows for z in rows if r.rec==z.rec and r.count==z.count
              and r.change*z.change<0 and r.change==-z.change}
    assert moved==direct
    targets = None if any(r.target is None for r in rows) else {r for r in rows if r.target}
    nums = [len(rows),len({r.day for r in rows}),'-' if targets is None else len(targets),
            len(mixed),len(moved),len({r.day for r in moved}),
            '-' if targets is None else len(moved & targets)]
    return nums,moved


def run(p,secs,obs,log):
    prev = {}
    last = set()
    print('scores groups nonzero mixed-cells movable movable-groups movable-with-nonzero')
    for level,title in enumerate(NAMES):
        entries,audit = independent(p,secs,level)
        if level==0:
            assert log==audit
            assert entries==[Entry(r.group,r.rec,r.line,r.x[9],r.change,r.target) for r in obs]
        if level<6:
            assert len(audit)==795
        byline = {r.line:r for r in entries}
        assert len(byline)==len(entries)
        for i,r in prev.items():
            z = byline[i]
            assert z.cell==r.cell and z.change==r.change and (level==6 or z.target==r.target)
        nums,moved = summarize(entries)
        assert last<={r.line for r in moved}
        last = {r.line for r in moved}
        print(title,*nums)
        if level<6:
            print('  targets',sorted(Counter(z[2] for z in audit if z[1] in byline).items()))
        prev = byline
    print('all 795 statuses and strict keys match, nested signs and opposite-sign witnesses verified')


if __name__=='__main__':
    run(*baseline(*map(Path,sys.argv[1:])))
