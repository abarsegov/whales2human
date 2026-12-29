"""Check field positions by reading schema, never executing R or emitting row values."""
from collections import Counter, defaultdict
from hashlib import sha256
import re
import struct
import sys

from minutes import OLD, LARGE, open_gzip, archive
from roster import checked,day,groups


def schema(path,digest,at,n,expected,max_size):
    with open_gzip(path,digest) as f:
        f.seek(at)
        frame = f.read(max_size)
    kind,ncol = struct.unpack_from(">II",frame)
    assert kind&255==19 and 1<ncol<300,(kind,ncol)
    # Locate the column-name vector using its length and the exact first two names.
    prefix = b"".join(struct.pack(">II",0x40009,len(name))+name.encode()
                      for name in list(expected)[:2])
    begin = frame.index(prefix)
    fmt,names_n = struct.unpack_from(">II",frame,begin-8)
    assert fmt&255==16 and names_n==ncol,(fmt,names_n)
    assert frame.count(prefix)==1
    markers = re.compile(rb"\x00\x00[\x00-\x07][\x0a\x0d\x0e\x10\x13]"+re.escape(struct.pack(">I",n)))
    offsets = [at+m.start() for m in markers.finditer(frame,8,begin-8)]
    assert len(offsets)==ncol, (len(offsets),ncol)
    cursor = begin
    names = []
    for j in range(ncol):
        char,l = struct.unpack_from(">Ii",frame,cursor)
        assert char&255==9 and 0<=l<=160
        names.append(frame[cursor+8:cursor+8+l].decode("ascii"))
        cursor+=8+l
    for name,offset in expected.items():
        assert names.count(name)==1 and offsets[names.index(name)]==offset,name
    print("schema rows",n,"columns",ncol,"verified",*expected)


def identities(old,new):
    schema(old,OLD,8806,26165,dict(Start_UTC=8814,Tag_ID=218218,sfromtot=663031,
           depth_mean=1081687,pitch_mean=1291015),6500000)
    schema(new,LARGE,177151528,37301,dict(datetime=177151536,Deploy=177450028,
           sfromtot=178084153,audits=185290117,aud_deploy=222191607),56000000)


def trace(old,new):
    v,pairs = checked(old)
    tag,utc,elapsed = v[:3]
    names,stamp,ticks,who,flags = archive(new,set(tag))
    def ms(x):
        return round(float(x)*1000)
    by_time,by_tick,series = defaultdict(list),Counter(),defaultdict(list)
    for j,name in enumerate(names):
        by_time[name,ms(stamp[j])].append(j)
        by_tick[name,ms(ticks[j])]+=1
        series[name].append(ms(stamp[j]))
    roles = defaultdict(set)
    for pack in pairs.values():
        for i,c in pack:
            for k in (i-1,i):
                roles[k].add("edge")
            for k in (c-1,c):
                roles[k].add("control")
    loss,role,count = Counter(),Counter(),Counter()
    kept = {}
    for i in sorted(roles):
        label,t,u = tag[i],ms(utc[i]),ms(elapsed[i])
        hits = by_time[label,t]
        if len(hits)==1:
            j, = hits
            assert ms(ticks[j])==u and who[j]==label and flags[j]==1
            kept[i]=j
            continue
        if hits:
            reason = "duplicate"
        elif t<min(series[label]):
            reason = "before"
        elif t>max(series[label]):
            reason = "after"
        else:
            reason = "interior"
        loss[reason]+=1
        role["+".join(sorted(roles[i]))]+=1
        count[by_tick[label,u]]+=1
    assert (len(roles),len(kept))==(174,164)
    print("unmatched",sorted(loss.items()),"roles",sorted(role.items()),"elapsed hits",sorted(count.items()))
    # Byte k is the generic coverage status of physical row k+1 in S148M.
    mask = bytes(2 if i not in roles else int(i in kept) for i in range(len(tag)))
    print("mask SHA-256",sha256(mask).hexdigest())
    dates = {}
    for key,pack in pairs.items():
        success = []
        missing = Counter()
        for i,c in pack:
            absent = tuple(r for r,k in (("edge",i),("control",c)) if k not in kept or k-1 not in kept)
            if absent:
                missing["+".join(absent)]+=1
                continue
            for k in (i,c):
                a,b = kept[k-1],kept[k]
                for arr,j0,j1 in ((utc,k-1,k),(elapsed,k-1,k),(stamp,a,b),(ticks,a,b)):
                    assert ms(arr[j1])-ms(arr[j0])==60000
            success.append(day(tag[i]))
        dates[key]=set(success)
        print(*key,"complete",len(success),"date/block",groups(success),"losses",sorted(missing.items()))
    for tilt in (60,70):
        common = dates[tilt,"start"] & dates[tilt,"end"]
        print(tilt,"dates in both",len(common),"in either",len(dates[tilt,"start"] | dates[tilt,"end"]))


if __name__=="__main__":
    identities(*sys.argv[1:3])
    if "--schema" not in sys.argv:
        trace(*sys.argv[1:3])
