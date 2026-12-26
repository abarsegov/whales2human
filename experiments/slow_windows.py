"""SW-02–04. Exact scheduling bounds and a forward control-matching rule."""
from collections import defaultdict
from dataclasses import dataclass
import sys

from slow_windows_read import CLOCKS,read


def delta(edge):
    _,_,a,b = edge
    x,y = int(a[0]>0),int(b[0]>0)
    u,v = int(a[1]=='other'),int(b[1]=='other')
    # Raw, screened, lower and upper under unknown consistent credit.
    # With disjoint windows, one disputed entry cannot occur twice.
    return (x-y,u-v,u-y,x-v)


def add(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


@dataclass(frozen=True)
class State:
    n: int = 0
    cost: int = 0
    ways: int = 1
    lo: tuple = (0,0,0,0)
    hi: tuple = (0,0,0,0)

    def then(self,other):
        return State(self.n+other.n,self.cost+other.cost,self.ways*other.ways,
                     add(self.lo,other.lo),add(self.hi,other.hi))

    def merge(self,other):
        here = self.n,-self.cost
        there = other.n,-other.cost
        if here!=there:
            return self if here>there else other
        return State(self.n,self.cost,self.ways+other.ways,
                     tuple(map(min,self.lo,other.lo)),tuple(map(max,self.hi,other.hi)))

    def ranges(self):
        return self.lo[0],self.hi[0],self.lo[1],self.hi[1],self.lo[2],self.hi[3]


def improve(table,k,value):
    table[k] = table[k].merge(value) if k in table else value


def local(edges,closest):
    # A minute holds at most six non-overlapping starts, hence three pairs.
    # Visit each admissible set once, in increasing edge order.
    result = {}
    def extend(start,used,state):
        if used:
            improve(result,(min(used),max(used)),state)
        if len(used)==6:
            return
        for j in range(start,len(edges)):
            e = edges[j]
            t,u = e[:2]
            if any(min(abs(t-i),abs(u-i))<10 for i in used):
                continue
            change = delta(e)
            item = State(1,abs(t-u) if closest else 0,1,change,change)
            extend(j+1,used+(t,u),state.then(item))
    extend(0,(),State())
    return result


def solve(edges,closest=False):
    groups = defaultdict(list)
    for e in edges:
        groups[(e[0]-4410)//60].append(e)
    dp = {-1:State()}
    for minute in sorted(groups):
        start = 4410+minute*60
        prior = {}
        # Gaps of ten seconds or more cannot affect any later choice.
        for last,old in dp.items():
            improve(prior,max(last,start-10),old)
        dp = dict(prior)  # no pair selected this minute
        for (first,last),sub in local(groups[minute],closest).items():
            for end,old in prior.items():
                if first-end>=10:
                    improve(dp,last,old.then(sub))
    final = {}
    for old in dp.values():
        improve(final,0,old)
    return final[0]


def display(label,st,ways=True):
    if not st.n:
        print(label,'no pairs')
        return
    nums = st.ranges()
    print(label,st.n,*([st.cost if st.cost else '-',st.ways] if ways else []),*nums,
          '|',*(f'{100*v/st.n:+.3f}' for v in nums))


def bounds(data,mode):
    settings = [('nominal',v) for v in (False,True)] if mode=='nominal' else [(k,False) for k in CLOCKS[1:]]
    print('clock sender pairs cost-or-dash schedules raw-lo hi screened-lo hi credit-lo hi | pp')
    for key,close in settings:
        a,b = [solve(data[key,side],close) for side in 'ab']
        for tag,st in [('a',a),('b',b),('both',a.then(b))]:
            display(key+('-closest' if close else '')+' '+tag,st)


def online(edges,phase):
    options = defaultdict(list)
    for edge in edges:
        t,u = edge[:2]
        assert t-u>=10
        if t%10==u%10==phase:
            options[t].append(edge)
    used,hit,st = set(),[0,0,0,0],State()
    for t in sorted(options):
        choice = max((e for e in options[t] if e[1] not in used),
                     key=lambda e:e[1],default=None)
        if choice is None:
            continue
        assert t not in used
        used.update(choice[:2])
        hit = [v+int(test) for v,test in zip(hit,
               [x[0]>0 for x in choice[2:]]+[x[1]=='other' for x in choice[2:]],strict=True)]
        change = delta(choice)
        st = st.then(State(1,0,1,change,change))
    assert len(used)==2*st.n and all(t%10==phase for t in used)
    return st,hit


def phases(data):
    print('phase sender raw-cue control screened-cue control | pairs raw-lo hi screened-lo hi credit-lo hi | pp')
    for phase in range(0,10,2):
        (a,xa),(b,xb) = [online(data['earlier',side],phase) for side in 'ab']
        for tag,st,h in [('a',a,xa),('b',b,xb),('both',a.then(b),add(xa,xb))]:
            print(phase,tag,*h,'|',end=' ')
            display('',st,False)


if __name__=='__main__':
    path,mode = sys.argv[1:]
    data = read(path)
    if mode in ('nominal','clock'):
        bounds(data,mode)
    elif mode=='phase':
        phases(data)
    else:
        raise ValueError(mode)
