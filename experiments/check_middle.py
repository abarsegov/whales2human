from pathlib import Path
import sys
from collections import Counter
import numpy as np
import importlib.util
spec=importlib.util.spec_from_file_location('check_rival',Path(__file__).with_name('check_rival.py'))
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
read_rows,RATE,T,D1,R1,D4,R4,D5,R5=(m.read_rows,m.RATE,m.T,m.D1,m.R1,m.D4,m.R4,m.D5,m.R5)

rows,fs=read_rows(Path(sys.argv[1]))
alive=[]; tracks=[]; accepted=[]
for row in rows:
 if abs(row[R4])<.7 or abs(row[R5])<.7 or max(abs(row[D4]),abs(row[D5]))>=18: continue
 now=int(row[T]); alive[:]=[k for k in alive if now-k['last'][T]<=25*RATE]
 matches=[]
 for k in alive:
  wait=(now-k['last'][T])/RATE
  miss=max(abs(row[D5]-k['d5']),abs(row[D4]-k['d4']))/(.35+.03*wait)
  if miss<1: matches.append((miss,k))
 if matches:
  k=min(matches,key=lambda x:x[0])[1]; k['rows'].append(row); k['last']=row; k['d5']=.6*k['d5']+.4*row[D5]; k['d4']=.6*k['d4']+.4*row[D4]
 else:
  k={'id':len(tracks),'rows':[row],'last':row,'d5':row[D5],'d4':row[D4]}; tracks.append(k); alive.append(k)
 accepted.append((row,k['id']))
hist=[]
for k in tracks:
 a=k['rows']
 for i in range(5,len(a)):
  h=a[i-5:i+1]; file=int(h[-1][0]); gaps=np.diff([int(x[T]) for x in h]); p=np.median(gaps)
  if int(h[0][0])!=file or np.any(gaps<.25*RATE) or np.any(gaps>1.5*RATE) or np.any(abs(gaps-p)>.2*p): continue
  last=int(h[-1][T]); decision=last+1.6*p
  if (i+1<len(a) and a[i+1][T]<=decision) or last+2.2*p+.1*RATE>file*60*RATE: continue
  hist.append((file,h,k['id']))
print('eligible',len(hist),'warmup',sum(f<=4 for f,_,_ in hist),'test',sum(f>4 for f,_,_ in hist))
c=Counter(); unique={x:set() for x in ('early','middle','late')}; perfile={}; support=conflict=0
for f,h,bid in hist:
 if f<=4: continue
 counts=Counter(); paths=Counter()
 for left,right in zip(h,h[1:]):
  dt=right[T]-left[T]; candidates=[(r,k) for r,k in accepted if r[T]>left[T] and r[T]<right[T]]
  for name,lo,hi in [('early',.15,.35),('middle',.4,.6),('late',.65,.85)]:
   eligible=[(r,k) for r,k in candidates if lo*dt<=r[T]-left[T]<=hi*dt and max(abs(r[D4]-left[D4]),abs(r[D5]-left[D5]),abs(r[D4]-right[D4]),abs(r[D5]-right[D5]))<=.6]
   if eligible:
    c[name+'_gaps']+=1; counts[name]+=1; unique[name].add((f,int(left[T]),int(right[T])))
    if name=='middle':
     paths.update(set(k for r,k in eligible)); measurable=[r for r,k in eligible if min(abs(left[R1]),abs(right[R1]),abs(r[R1]))>=.7]
     if measurable:
      if any(max(abs(r[D1]-left[D1]),abs(r[D1]-right[D1]))<=1 for r in measurable): support+=1
      else: conflict+=1
 for name in unique:
  if counts[name]>=3: c[name+'_histories']+=1
 if paths and max(paths.values())>=3: c['same_path_histories']+=1
 perfile.setdefault(f,Counter()).update({name:int(counts[name]>=3) for name in unique}); perfile[f]['histories']+=1
print(dict(c)); print('unique gaps', {k:len(v) for k,v in unique.items()}); print('channel1 measurable gaps support/conflict',support,conflict); print('by file', {k:dict(v) for k,v in perfile.items()})
