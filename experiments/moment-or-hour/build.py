"""one table of all whales of the Atlantic recorders: recorder, recording, start and end (h since 2016), bearing, log pace, noise, loudness"""
import csv,gzip,sys,numpy as np
from pathlib import Path
R=Path(sys.argv[1])
F=[f"adeon/pace-{k}.csv" for k in ("test-ble","test-other","test-third","development","late")]+[f"aeon/{k}-pace.csv" for k in ("sides","last","inner","course","again","third")]+["aeon/pace.csv"]
seen=set(); out=[]
for f in F:
    new=set(); c=0
    for r in csv.DictReader(open(R/f)):
        rec=r["recording"]
        if rec in seen: c+=1; continue
        new.add(rec); unit,s=rec.split(".")
        t=(np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}")-np.datetime64("2016-01-01"))/np.timedelta64(1,"h")
        out.append((r["station_day"][:-8].split("-")[0]+unit,rec,t+float(r["start"])/3600,t+float(r["end"])/3600,float(r["bearing"]),float(np.log(float(r["pace"]))),float(r["noise"]),float(r["snr"]),float(r["steady"])))
    seen|=new; print(f,len(new),'recordings, whales already there',c)
out.sort(); 
with gzip.GzipFile("whales.csv.gz","wb",mtime=0) as z:
    z.write(b"recorder,recording,start,end,bearing,pace,noise,loud,clicks\n")
    for o in out: z.write(("%s,%s,%.4f,%.4f,%.1f,%.4f,%.1f,%.1f,%d\n"%(o[0],o[1],o[2],o[3],o[4],o[5],o[6],o[7],o[8])).encode())
print(len(out))
