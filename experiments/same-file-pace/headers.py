"""FL179. Optional public STREAMINFO-only check, no audio decoding or file writes."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal as D
import csv,gzip,io,json,re,sys
from pathlib import Path
from urllib.parse import quote,urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import git,TABLE

BUCKET = 'https://storage.googleapis.com/'
NAME = 'noaa-passive-bioacoustic'


def selection():
    data = git(TABLE,'c08ba71d87b7ab509b2a9b8bc376e93474f63942')
    first = {}
    for i,x in enumerate(csv.DictReader(io.StringIO(gzip.decompress(data).decode())),1):
        file = x['file']
        if not re.fullmatch(r'AMAR\d+\.\d+\.\d{8}T\d{6}Z\.flac',file):
            raise ValueError('unexpected name')
        t = datetime.strptime(file.split('.')[-2],'%Y%m%dT%H%M%SZ')
        if t<datetime(2016,8,1) or t.hour*3600+60*t.minute+t.second+11160>=86400:
            continue
        tag = x['recorder']
        key = tag,file
        first[key] = min(first.get(key,(D('Infinity'),)),(D(x['start']),i,D(x['end']),t))
    assert len(first)==8424
    per_station = {}
    for (tag,file),(_,i,end,t) in first.items():
        station = int(tag.split('_stn')[1])
        item = (-end,t,i,file,tag)
        per_station[station] = min(item,per_station.get(station,item))
    assert len(per_station)==8
    return sorted(per_station.items())


def duration(buf):
    assert len(buf)==42 and buf[:4]==b'fLaC' and buf[4]&127==0 and int.from_bytes(buf[5:8],'big')==34
    word = int.from_bytes(buf[18:26],'big')
    hz,n = word>>44, word&((1<<36)-1)
    bits = ''.join(f'{b:08b}' for b in buf[8:])
    assert hz==int(bits[80:100],2) and n==int(bits[108:144],2)
    assert hz==250000
    return D(n)/hz if n else None


def lookup(item):
    station,(neg,t,i,file,tag) = item
    pre = f'jasco/audio/jasco-esrf/stn{station}/'
    params = urlencode(dict(prefix=pre,delimiter='/',maxResults=100,fields='prefixes'))
    with urlopen(BUCKET+'storage/v1/b/'+NAME+'/o?'+params,timeout=15) as r:
        meta = json.loads(r.read(100000))
    rec = tag.split('_')[0].lower()
    paths = [s for s in meta.get('prefixes',[]) if s.startswith(pre) and
             '_'+rec+'.' in s.lower() and '.250000.' in s and s.endswith('/')]
    if len(paths)!=1:
        return 'ambiguous catalog'
    url = BUCKET+NAME+'/'+quote(paths[0]+'audio/'+file)
    req = Request(url,headers={'Range':'bytes=0-41','Accept-Encoding':'identity'})
    with urlopen(req,timeout=20) as r:
        if r.status!=206 or not r.headers.get('Content-Range','').startswith('bytes 0-41/'):
            return 'no range support'
        duration_s = duration(r.read(42))
    if duration_s is None:
        return 'unknown length'
    return (duration_s,-neg)


def safe(item):
    try:
        return lookup(item)
    except HTTPError as exc:
        return 'HTTP '+str(exc.code)
    except Exception as exc:
        return type(exc).__name__


if __name__=='__main__':
    selected = selection()
    with ThreadPoolExecutor(max_workers=3) as pool:
        result = list(pool.map(safe,selected))
    ok = [entry for entry in result if isinstance(entry,tuple)]
    print('sampled stations, known lengths',len(result),len(ok))
    print('unresolved',sorted(x for x in result if isinstance(x,str)))
    if ok:
        print('minimum and maximum file durations seconds',min(x for x,y in ok),max(x for x,y in ok))
        print('printed end strictly after 64 / compatible with length / file ends before 65',
              sum(y>64 for x,y in ok),sum(y-D('.05')<=x for x,y in ok),sum(x<65 for x,y in ok))
