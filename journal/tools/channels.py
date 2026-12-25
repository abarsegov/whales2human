"""Channels, rate, bits and length of one sound file from every folder of the NOAA archive that holds sound.

    python3 -I channels.py afsc/ boem/audio/ dclde/ ...     writes channels.csv: folder|file|channels|rate|bits|seconds|files listed|more"""
import json,struct,sys,time,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
B='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
def ask(u,h={}):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=60).read()
        except Exception as e: time.sleep(1.5**k)
    return b''
def ls(p):
    d=json.loads(ask(B+urllib.parse.urlencode({'prefix':p,'delimiter':'/','maxResults':400,'fields':'nextPageToken,prefixes,items(name,size)'})) or '{}')
    t=d.get('nextPageToken'); pre=d.get('prefixes',[])
    while t and pre:
        e=json.loads(ask(B+urllib.parse.urlencode({'prefix':p,'delimiter':'/','maxResults':1000,'pageToken':t,'fields':'nextPageToken,prefixes'})) or '{}'); pre+=e.get('prefixes',[]); t=e.get('nextPageToken')
        if len(pre)>3000: break
    snd=[x for x in d.get('items',[]) if x['name'].lower().endswith(('.flac','.wav'))]
    row=None
    if snd:
        x=snd[len(snd)//2]; b=ask('https://storage.googleapis.com/noaa-passive-bioacoustic/'+urllib.parse.quote(x['name']),{'Range':'bytes=0-4095'})
        ch=sr=bits=0
        if b[:4]==b'fLaC':
            v=int.from_bytes(b[18:26],'big'); sr=v>>44; ch=((v>>41)&7)+1; bits=((v>>36)&31)+1; n=v&((1<<36)-1); dur=n/sr if sr else 0
        else:
            i=b.find(b'fmt '); 
            if i>0: ch,sr=struct.unpack('<HI',b[i+10:i+16]); bits=struct.unpack('<H',b[i+22:i+24])[0]
            dur=int(x['size'])/max(1,ch*sr*bits/8)
        row=(p,x['name'].rsplit('/',1)[1],ch,sr,bits,round(dur),len(snd),bool(t))
    return pre,row
todo=[a for a in sys.argv[1:]]; out=open('channels.csv','w')
with ThreadPoolExecutor(48) as ex:
    f={ex.submit(ls,p) for p in todo}; n=0
    while f:
        done,f=wait(f,return_when=FIRST_COMPLETED)
        for d in done:
            pre,row=d.result(); n+=1
            if row: out.write('|'.join(map(str,row))+'\n')
            for q in pre: f.add(ex.submit(ls,q))
        if n%500<2: print(n,len(f),time.strftime('%H:%M:%S'),flush=True)
print('end',n)
