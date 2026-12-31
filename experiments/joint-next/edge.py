"""FL113. Invert the fixed peak selector and audit edge exclusions."""
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from intervene import pinned,evidence
from peaks import ANCHORS,get_data,peak,differences

H = 120


def allowed(x,p):
    # A selected peak must at least be inside the search. For each
    # possible centre perform direct maximization including all ties.
    energy = {t:sum(q*q for q in differences(x,t,12)) for t in range(p-2*H,p+2*H+1)}
    direct = {c for c in range(p-H,p+H+1)
              if max(range(c-H,c+H+1),key=energy.get)==p}
    # A left tie would win against p. A right tie cannot.
    lower = max([p-H]+[t+H+1 for t in energy if t<p and energy[t]>=energy[p]])
    upper = min([p+H]+[t-H-1 for t in energy if t>p and energy[t]>energy[p]])
    assert direct and direct==set(range(lower,upper+1))
    for c in (lower-1,lower,upper,upper+1):
        assert (peak(x,c)[0]==p)==(c in direct)
    return direct


def examine(data,ledger,index):
    key,other = ANCHORS[index],ANCHORS[1-index]
    x,own = data[key]
    source = data[other][1]
    core = D(ledger[other][('coreA','coreB')[index]])
    mapped = [round(core+(t-source[0])) for t in source[index:]]
    clocks = list(map(round,source[index:]))
    native = list(map(round,own[1-index:]))
    assert len(native)==len(mapped)==len(clocks)==7
    lags,translations,points = [],[],[]
    failures = []
    for i,(a,b,s) in enumerate(zip(native,mapped,clocks)):
        p,v = peak(x,a)
        q,w = peak(x,b)
        points.append(p)
        original = [0]*7 if not index else [-12,-13,-14,-14,-14,-15,-15]
        assert q-p==original[i]
        eligible = allowed(x,p)
        assert a in eligible and ((q==p)==(b in eligible))
        translations.append({t-b for t in eligible})
        direction = 1 if index else -1
        lags.append({direction*(t-s) for t in eligible})
        union = sorted(set(range(a-H,a+H+1))|set(range(b-H,b+H+1)))
        first = max(union,key=lambda c:sum(z*z for z in differences(x,c,12)))
        edge = abs(p-b)>H and v>w and first==p
        if p!=q:
            failures.append(edge)
        print(key[0],i+1,'native within own',p-a,'projected within own search',q-b,
              'native within projected search',p-b,'projected within native search',q-a,
              'native strictly stronger',v>w,'edge explains',edge)
    print(key[0],'boundary explanations',sum(failures),'of',len(failures))
    good = set.intersection(*translations)
    if good:
        print(key[0],'common translation',min(good),max(good),'nearest',min(good,key=lambda t:(abs(t),t)))
    else:
        print(key[0],'no common translation')
    return points,clocks,set.intersection(*lags)


def main(may,library,folder,audio):
    sys.path.extend([str(Path(p).resolve()) for p in (library,audio)])
    base,folder = Path(may),Path(folder)
    rows = evidence(folder,base)
    ledger = {(r['source'],int(r['row'])):r for r in rows if (r['source'],int(r['row'])) in ANCHORS}
    assert len(ledger)==2
    lines = pinned(folder/'inputs.sha256','5d75c739a11d11eabafc81965c38331f66c1d88a')
    pins = {p:h for h,p in map(str.split,lines)}
    data = {key:get_data(key,base,pins) for key in ANCHORS}
    a,b = [examine(data,ledger,j) for j in range(2)]
    band = set(range(71400-720,71400+721))
    exact = a[2]&b[2]&band
    def direct(lag):
        return all(peak(data[key][0],mark+sign*lag)[0]==point
                   for key,(points,clocks,_),sign in zip(ANCHORS,[a,b],[-1,1])
                   for mark,point in zip(clocks,points))
    if exact:
        low,high = min(exact),max(exact)
        assert exact==set(range(low,high+1))
        for u in (low-1,low,high,high+1):
            assert (direct(u) and u in band)==(u in exact)
        print('bidirectional lag',low,high,'inclusive, count',len(exact))
    else:
        print('no bidirectional lag')
    for k in ANCHORS:
        lag = int(ledger[k]['coreB'])-int(ledger[k]['coreA'])
        assert (direct(lag) and lag in band)==(lag in exact)
        print('fixed lag from',k[0],lag,'compatible',lag in exact)
    delta = [v-u for u,v in zip(a[0],b[0])]
    print('native peak lags',*delta,'span',max(delta)-min(delta),'fits 31 positions',max(delta)-min(delta)<=30)
    print('FL112 offsets, exhaustive maximizers, inequalities and edge checks agree')


if __name__=='__main__':
    main(*sys.argv[1:])
