"""FL112. Audited peak reuse and waveform assignment on the two May tags."""
from array import array
from decimal import Decimal as D
from hashlib import sha256
from itertools import permutations
from math import factorial,fsum,sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from intervene import HZ,clip,evidence,pinned

ANCHORS = (('a15',14),('b19',12))
MOVES = (0,-3000,-1500,1500,3000)


def get_data(key,base,pins):
    import soundfile as sf
    import xlrd
    tag,num = key
    path = base/'S04'/(clip(tag)+'.flac')
    assert sha256(path.read_bytes()).hexdigest()==pins[path.name]
    with sf.SoundFile(str(path)) as f:
        assert (f.samplerate,f.channels,f.subtype,f.format)==(60000,1,'PCM_16','FLAC')
        samples = array('h')
        samples.frombytes(bytes(f.buffer_read(f.frames,dtype='int16')))
        assert samples.itemsize==2 and len(samples)==f.frames
    p = path.with_suffix('.xls')
    assert sha256(p.read_bytes()).hexdigest()==pins[p.name]
    sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
    fields = sheet.row_values(num-1)
    times = [D(str(v))*HZ for v in fields[4:] if isinstance(v,float)]
    assert int(fields[0])==len(times)==(8 if tag=='a15' else 7)
    assert all(t<u for t,u in zip(times,times[1:]))
    print(tag,'verified mono 60 kHz PCM16','frames',len(samples),'marks',len(times))
    return samples,times


def differences(x,centre,h):
    assert 0<=centre-h and centre+h<len(x)
    return [x[j+1]-x[j] for j in range(centre-h,centre+h)]


def peak(x,t):
    left = round(t)-120
    square = [d*d for d in differences(x,round(t),132)]
    levels = [sum(square[:24])]
    for j in range(240):
        levels.append(levels[-1]-square[j]+square[j+24])
    direct = [sum(d*d for d in differences(x,c,12)) for c in range(left,left+241)]
    assert levels==direct
    value = max(levels)
    return left+levels.index(value),value


def compare(key,data,ledger,idx):
    other = ANCHORS[1-idx]
    x,ts = data[key]
    source = data[other][1]
    r = ledger[other]
    assert r['confirm']=='1'
    to = D(r[('coreA','coreB')[idx]])
    expected = [to+(u-source[0]) for u in source[idx:]]
    native = [peak(x,u) for u in ts[1-idx:]]
    assert len(expected)==len(native)==7
    offsets,clean,points,strong = [],[],[],0
    controls = [0]*4
    for (pos,energy),guess in zip(native,expected):
        found = [peak(x,guess+d) for d in MOVES]
        offsets.append(found[0][0]-pos)
        strong += int(all(energy>q for _,q in found[1:]))
        for j,(_,q) in enumerate(found[1:]):
            controls[j] += int(energy>q)
        points.append(pos)
        clean.append(not any(z in (-32768,32767) for z in x[pos-36:pos+37]))
    print(key[0],'projected minus native peak frames',*offsets)
    print(key[0],'stronger than shifted -50 -25 +25 +50 ms',*controls,'all four',strong,
          'rail positions',[i+1 for i,q in enumerate(clean) if not q])
    return points,clean,strong>=6 and not any(offsets)


def cosine(a,b):
    aa = sum(i*i for i in a)
    bb = sum(j*j for j in b)
    assert aa and bb and len(a)==len(b)==48
    return abs(sum(i*j for i,j in zip(a,b)))/sqrt(aa*bb)


def pairing(grid,keep):
    n = len(keep)
    if not n:
        print('no retained pairs')
        return False
    observed = fsum(grid[i][i] for i in keep)
    totals = [fsum(grid[i][j] for i,j in zip(keep,perm)) for perm in permutations(keep)]
    assert len(totals)==factorial(n) and totals[0]==observed
    beaten = sum(v>=observed-1e-12 for v in totals)
    mutual = sum(all(grid[i][i]>max(grid[i][j],grid[j][i]) for j in keep if i!=j) for i in keep)
    print('positions',[i+1 for i in keep],'mean %.8f best %.8f'%(observed/n,max(totals)/n))
    print('equal or better',beaten,'of',len(totals),'mutual',mutual,'of',n)
    return n>=4 and beaten==1 and 2*mutual>n


def run(may,library,folder,audio):
    sys.path.extend([str(Path(p).resolve()) for p in (library,audio)])
    base = Path(may)
    folder = Path(folder)
    rows = evidence(folder,base)
    anchors = [r for r in rows if (r['source'],int(r['row'])) in ANCHORS]
    ledger = {(r['source'],int(r['row'])):r for r in anchors}
    assert len(ledger)==len(anchors)==2
    lines = pinned(folder/'inputs.sha256','5d75c739a11d11eabafc81965c38331f66c1d88a')
    pins = {p:h for h,p in map(str.split,lines)}
    data = {key:get_data(key,base,pins) for key in ANCHORS}
    (l,lc,lp),(r,rc,rp) = [compare(k,data,ledger,j) for j,k in enumerate(ANCHORS)]
    x,y = [data[key][0] for key in ANCHORS]
    grid = [[max(cosine(differences(x,i,24),differences(y,j+d,24)) for d in range(-12,13))
             for j in r] for i in l]
    print('same peak and energy criterion',lp and rp)
    full = pairing(grid,list(range(7)))
    clear = pairing(grid,[j for j in range(7) if lc[j] and rc[j]])
    print('waveform criterion',full and clear)
    print('independent centres and integer energy checks passed')


if __name__=='__main__':
    run(*sys.argv[1:])
