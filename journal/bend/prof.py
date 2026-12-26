"""temperature and salt of GoMOFS (NOAA) at the stations nearest to our recorders, 2025, every fifth day at 12 UTC -> sound speed (Mackenzie 1981)"""
import io,sys,datetime as dt,urllib.request,numpy as np,h5py,pickle,time
from concurrent.futures import ThreadPoolExecutor
BASE="https://noaa-nos-ofs-pds.s3.amazonaws.com/gomofs/netcdf/"
PL={"entrance":(42.304,-65.988),"second":(42.841,-66.731),"georges":(42.621,-68.143),"jordan":(43.806,-67.680),"wilkinson":(42.866,-70.064)}
def one(d):
    n=f"{d:%Y/%m/%d}/gomofs.t12z.{d:%Y%m%d}.stations.nowcast.nc"
    for k in range(4):
        try: f=h5py.File(io.BytesIO(urllib.request.urlopen(BASE+n,timeout=90).read())); break
        except Exception as e:
            if k==3: print(d,repr(e)[:80]); return None
            time.sleep(2)
    lat,lon=f['lat_rho'][:],f['lon_rho'][:]; h,hc,s,c=f['h'][:],float(f['hc'][()]),f['s_rho'][:],f['Cs_r'][:]
    out={}
    for p,(a,b) in PL.items():
        km=np.hypot((lat-a)*111.2,(lon-b)*111.2*np.cos(np.radians(a)))
        for i in np.argsort(km)[:3]:
            z=-h[i]*(hc*s+h[i]*c)/(hc+h[i]); T,Sa=f['temp'][-1,i],f['salt'][-1,i]
            v=1448.96+4.591*T-5.304e-2*T**2+2.374e-4*T**3+1.340*(Sa-35)+1.63e-2*z+1.675e-7*z**2-1.025e-2*T*(Sa-35)-7.139e-13*T*z**3
            out[p,int(i)]=(float(km[i]),float(h[i]),z,T,Sa,v)
    return d,out
if __name__=='__main__':
    days=[dt.date(2025,1,3)+dt.timedelta(5*i) for i in range(73)]
    with ThreadPoolExecutor(8) as p: R=[x for x in p.map(one,days) if x]
    pickle.dump(R,open(sys.argv[1],'wb')); print(len(R))
    for k,v in R[0][1].items(): print(k,'km %.1f depth %.0f'%v[:2])
    for m in (1,4,7,10):
        for d,o in R:
            if d.month==m and d.day<8:
                for p in PL:
                    k=[q for q in o if q[0]==p][0]; km,h,z,T,Sa,v=o[k]; zz=[5,30,60,100,150,200,240]
                    print(d,p,'c at',zz,np.interp(zz,z[::-1],v[::-1]).round(0).astype(int))
                break
