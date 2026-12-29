"""How many matched drift boundaries fit the generic audited-minute field?"""
from collections import Counter,defaultdict
import sys
import numpy as np

from minutes import archive
from roster import checked,day,groups


def select(v,large,ids,elapsed):
    name,t,s = v[:3]
    tag,utc,sec,aud,flag = large
    def key(a,b,c):
        return (a,round(float(b)*1000),round(float(c)*1000) if elapsed else 0)
    lookup = defaultdict(list)
    for j in range(len(utc)):
        if np.isfinite(utc[j]) and (not elapsed or np.isfinite(sec[j])):
            lookup[key(tag[j],utc[j],sec[j])].append(j)
    def grade(i,hits):
        if len(hits)!=1:
            return 0
        j = hits[0]
        if aud[j]!=name[i]:
            return 1
        return 3 if flag[j]==1 else 2
    states,window,disagree = {},{},0
    for i in ids:
        hits = lookup.get(key(name[i],t[i],s[i]),[])
        states[i] = grade(i,hits)
        # Different implementation: half-open windows, no time bin or hash.
        delta = utc-t[i]
        ok = (tag==name[i]) & (delta>=-.0005) & (delta<.0005)
        if elapsed:
            diff = sec-s[i]
            ok &= (diff>=-.0005) & (diff<.0005)
        found = np.flatnonzero(ok)
        if hits!=list(found):
            disagree += 1
        value = 0
        if len(found)==1:
            j, = found
            value = 1+int(name[i]==aud[j])*(1+int(flag[j]==1))
        window[i] = value
    return states,window,disagree


def ladder(pack,state,tag):
    result = []
    for gate in (0,1,2,3):
        keep = [(i,c) for i,c in pack if min(state[k] for k in (i-1,i,c-1,c))>=gate]
        dates = {day(tag[i]) for i,c in keep}
        result.append((len(keep),*groups(dates)))
    return result


def main(old,new):
    v, pairs = checked(old)
    large = archive(new,set(v[0]))
    print("Selected S2648R minutes",len(large[0]),"tags",len(set(large[0])))
    ids = sorted({k for pack in pairs.values() for i,c in pack for k in (i-1,i,c-1,c)})
    print("Each count is matches/dates/blocks. Roster -> unique minute -> audit tag -> flag 1.")
    for elapsed in (True,False):
        state,alt,num = select(v,large,ids,elapsed)
        print("UTC + elapsed" if elapsed else "UTC alone (diagnostic)")
        print("  unique requested minutes",len(ids),"grades",sorted(Counter(state.values()).items()),
              "alternate row differences",num)
        passes = []
        for (tilt,edge),pack in pairs.items():
            series = ladder(pack,state,v[0])
            independent = ladder(pack,alt,v[0])
            print(" ",tilt,edge," -> ".join("/".join(map(str,row)) for row in series))
            if num:
                print("    half-open check",independent)
            else:
                assert series==independent
            if tilt==60:
                passes.append(series[-1][1]==7)
        if elapsed:
            print("  full seven dates at both edges", "yes" if all(passes) else "no")


if __name__=="__main__":
    main(*sys.argv[1:])
