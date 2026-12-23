import sys,csv,math,collections,datetime,pathlib
book,table,deploy,*folders = sys.argv[1:]
import numpy as np
from scipy.io import loadmat
from openpyxl import load_workbook
W={'2014-04-16':[5720,5719],'2014-04-24':[5979,5987],'2014-04-29':[6052,5759],'2015-03-02':[5586],'2015-03-19':[5151,5133,6070],'2015-03-26':[5151],'2015-03-31':[5560,5151],'2015-04-01':[5759,5726],'2015-04-07':[5759],'2015-04-10':[5981,5979]}
D={'106a':-3,'106b':-2,'114a':-6,'114b':-8,'119a':4,'119b':6,'061b':40,'078a':None,'078b':251.5,'078c':195,'085a':196.5,'090a':162,'090b':-3437,'091a':None,'091b':None,'097a':-3436,'100a':-3434,'100b':-3435}
def tod(x): return x.hour*3600+x.minute*60+x.second+x.microsecond/1e6
on={}
with open(table,encoding='utf-8-sig',newline='') as f:
 for r in csv.DictReader(f):
  k=r['Tag'][2:]; t=r['TagOnTime']
  if k in D and t.count(':')==2:
   v=tod(datetime.time.fromisoformat(t)); assert k not in on or on[k]==v; on[k]=v
assert set(on)==set(D)
origin={k:on[k]-v for k,v in D.items() if v is not None}
origin['078a']=origin['078c']-2466.84; origin['091a']=on['091a']+3600-162;origin['091b']=origin['091a']+2011.47
with open(deploy,newline='') as f: bounds={r['tag'][5:]:r for r in csv.DictReader(f) if r['tag'][5:] in D}
assert set(bounds)==set(D)
tags={}
for k in D:
 year=2014 if k in ('106a','106b','114a','114b','119a','119b') else 2015
 date=(datetime.date(year,1,1)+datetime.timedelta(days=int(k[:3])-1)).isoformat()
 names=[p for folder in folders for p in pathlib.Path(folder).glob(f'sw{year%100:02d}_{k}prh10.mat')]
 assert len(names)==1,(k,names)
 m=loadmat(names[0],variable_names=['p','fs']);p=m['p'].ravel();fs=float(m['fs'].item()); b=bounds[k]
 tags[k]=(date,float(b['on_whale_s']),float(b['off_whale_s']),fs,np.r_[0,np.cumsum(np.isfinite(p)&(p<10))],len(p))
photos=collections.defaultdict(list)
for r in load_workbook(book,read_only=True,data_only=True).active.iter_rows(min_row=2,values_only=True):
 dt=r[0];ident=r[20]
 if not isinstance(dt,datetime.datetime) or dt.date().isoformat() not in W or not isinstance(ident,(int,float)) or not math.isfinite(ident) or int(ident)!=ident:continue
 photos[(dt.date().isoformat(),int(ident))].append((tod(dt),r[7]))
events=collections.defaultdict(list)
for (day,ident),items in photos.items():
 if ident in W[day]:continue
 flukes=sorted(t for t,part in items if str(part).upper().startswith('F'))
 prev=None
 for t in flukes:
  if prev is None or t-prev>=120:events[day].append(t)
  prev=t
def pack(ts):
 end=-float('inf'); n=0
 for t in sorted(ts):
  if t-300>=end:n+=1;end=t
 return n
def eligible(k,t):
 day,a,b,fs,cum,N=tags[k];x=t-300-origin[k];y=t-origin[k]
 if k in ('078c','091a'):
  cut,gap=(16346,13) if k=='078c' else (6432,11.23)
  if x<cut+gap and y>cut:return False,False
  if x>=cut+gap:x-=gap;y-=gap
 if x<a or y>b:return False,False
 i=math.ceil(x*fs-1e-8);j=math.ceil(y*fs-1e-8)
 if i<0 or j>N:return False,False
 return True,(cum[j]-cum[i]>=0.9*300*fs)
print('date candidates attached disjoint_attached shallow90 disjoint_shallow90')
tot=np.zeros(5,dtype=int)
for day in W:
 ev=events[day];attached=[];shallow=[]
 for t in ev:
  v=[eligible(k,t) for k in D if tags[k][0]==day]
  if any(a for a,s in v):attached.append(t)
  if any(s for a,s in v):shallow.append(t)
 vals=[len(ev),len(attached),pack(attached),len(shallow),pack(shallow)];tot+=vals
 print(day,*vals)
print('TOTAL',*tot)
print('fs:',{k:tags[k][3] for k in D})
print('Input: Tag and TagOnTime only; independent photo clustering and earliest-finish packing; finite p<10, one tag, >=90% of 300 seconds.')
