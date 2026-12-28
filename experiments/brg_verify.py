import argparse
import json
import math
import sys


def number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError('expected finite number')
    return float(x)


def integer(x):
    if isinstance(x, bool) or not isinstance(x, int):
        raise ValueError('expected integer')
    return x


def label(x):
    if not isinstance(x, str) or not x.strip():
        raise ValueError('expected nonblank string')
    return x


def directions(x):
    if not isinstance(x, list) or len(x) != 3:
        raise ValueError('expected three directions')
    out = []
    for p in x:
        if not isinstance(p, list) or len(p) != 2:
            raise ValueError('expected azimuth/elevation pair')
        az, el = map(number, p)
        if not -90 <= el <= 90:
            raise ValueError('invalid elevation')
        az, el = math.radians(az), math.radians(el)
        out.append((math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)))
    return out


def unit(az, el):
    return directions([[az, el]] * 3)[0]


def angle(v, d):
    n = math.sqrt(sum(x*x for x in v))
    if not n:
        raise ValueError('zero vector')
    dot = sum(x*y for x, y in zip(v, d))/n
    return math.degrees(math.acos(max(-1.0, min(1.0, dot))))


def verify(measurements, certificates):
    if not isinstance(measurements, list) or not isinstance(certificates, list):
        raise ValueError('inputs must be lists')
    records = {}
    for m in measurements:
        if not isinstance(m, dict):
            raise ValueError('measurement must be an object')
        key = (label(m['phase']), integer(m['index']))
        label(m['day'])
        if key in records:
            raise ValueError('duplicate measurement')
        directions(m['a_dirs']); directions(m['b_dirs']); integer(m['b_tick'])
        anchors = m['anchors']
        if not isinstance(anchors, list):
            raise ValueError('anchors must be a list')
        prev = None
        for a in anchors:
            t = integer(a['tick']); e = integer(a['echo_tick'])
            if e <= t or (prev is not None and t <= prev):
                raise ValueError('invalid anchor chronology')
            directions(a['direct']); directions(a['image'])
            prev = t
        records[key] = m
    seen = set()
    for c in certificates:
        if not isinstance(c, dict):
            raise ValueError('certificate must be an object')
        phase, idx = label(c['phase']), integer(c['index'])
        H, limit, cap = integer(c['H']), integer(c['speed_limit']), integer(c['cap'])
        key = (phase, idx, H, limit, cap)
        if H not in (868, 900) or limit not in (5, 20) or cap != 5 or key in seen:
            raise ValueError('invalid or duplicate certificate key')
        seen.add(key)
        m = records[(phase, idx)]
        radius, az = number(c['radius']), number(c['azimuth'])
        if not 5 <= radius <= 10000 or abs(radius/5 - round(radius/5)) > 1e-10:
            raise ValueError('invalid radius')
        aa, ae = number(c['a_az']), number(c['a_el'])
        a = unit(aa, ae)
        if not 0 < 500*a[2] < H:
            raise ValueError('A altitude outside water')
        errors = [angle(a, d) for d in directions(m['a_dirs'])]
        ids, hs = c['ids'], c['altitudes']
        if not isinstance(ids, list) or not ids or not isinstance(hs, list) or len(ids) != len(hs):
            raise ValueError('invalid trajectory')
        ids = [integer(i) for i in ids]
        if any(i < 0 or i >= len(m['anchors']) for i in ids) or any(x >= y for x, y in zip(ids, ids[1:])):
            raise ValueError('invalid anchor indices')
        azr = math.radians(az)
        x, y = radius*math.cos(azr), radius*math.sin(azr)
        last_t = last_h = None
        speeds = []
        for i, raw_h in zip(ids, hs):
            h = number(raw_h)
            if not 0 < h < H:
                raise ValueError('invalid altitude')
            anchor = m['anchors'][i]
            direct = (x, y, h)
            image = (x, y, 2*H-h)
            dist = math.hypot(radius, h)
            echo = math.hypot(radius, 2*H-h)
            if abs((anchor['echo_tick']-anchor['tick'])/16000 - (echo-dist)/1500) > 1e-9:
                raise ValueError('echo timing mismatch')
            errors.extend(angle(direct, d) for d in directions(anchor['direct']))
            errors.extend(angle(image, d) for d in directions(anchor['image']))
            t = anchor['tick']/16000 - dist/1500
            if last_t is not None:
                dt = t-last_t
                if dt <= 0:
                    raise ValueError('nonpositive emission interval')
                speeds.append(abs(h-last_h)/dt)
            last_t, last_h = t, h
        b_t = m['b_tick']/16000 - math.hypot(radius, last_h)/1500
        if b_t <= last_t:
            raise ValueError('nonpositive final emission interval')
        speeds.append(0.0)
        errors.extend(angle((x, y, last_h), d) for d in directions(m['b_dirs']))
        max_error, max_speed = max(errors), max(speeds)
        if max_error > cap + 1e-9 or max_speed > limit + 1e-9:
            raise ValueError('geometry exceeds bound')
        if abs(number(c['max_error'])-max_error) > 1e-6 or abs(number(c['max_speed'])-max_speed) > 1e-6:
            raise ValueError('reported maximum mismatch')
    return len(certificates)


def self_test():
    # Equal direct/image lengths at h=H give zero delay, so construct a
    # one-tick delay by solving the two-path equation for the altitude.
    H, r, delay = 900, 100, 1500/16000
    lo, hi = 0.0, float(H)
    for _ in range(100):
        h = (lo+hi)/2
        if math.hypot(r, 2*H-h)-math.hypot(r, h) > delay:
            lo = h
        else:
            hi = h
    h = (lo+hi)/2
    direct_el = math.degrees(math.atan2(h, r))
    image_el = math.degrees(math.atan2(2*H-h, r))
    m = {'phase':'test', 'index':0, 'day':'test', 'a_dirs':[[0,45]]*3,
         'b_dirs':[[0,direct_el]]*3, 'b_tick':32000,
         'anchors':[{'tick':0,'echo_tick':1,'direct':[[0,direct_el]]*3,'image':[[0,image_el]]*3}]}
    # Account for floating-point angular roundoff exactly as the verifier does.
    errs = [angle(unit(0,45), d) for d in directions(m['a_dirs'])]
    errs += [angle((r,0,h),d) for d in directions(m['b_dirs'])]
    errs += [angle((r,0,h),d) for d in directions(m['anchors'][0]['direct'])]
    errs += [angle((r,0,2*H-h),d) for d in directions(m['anchors'][0]['image'])]
    c = {'phase':'test','index':0,'H':H,'speed_limit':5,'cap':5,'radius':r,'azimuth':0,
         'ids':[0],'altitudes':[h],'a_az':0,'a_el':45,'max_speed':0,'max_error':max(errs)}
    assert verify([m], [c]) == 1 and verify([m], []) == 0
    for change in ({'radius':101}, {'altitudes':[h-1]}, {'max_error':1}, {'ids':[0,0]}):
        bad = dict(c); bad.update(change)
        try:
            verify([m], [bad])
        except (ValueError, KeyError, TypeError):
            pass
        else:
            raise AssertionError('altered certificate accepted')
    print('self-test passed')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('measurements', nargs='?')
    parser.add_argument('certificates', nargs='?')
    args = parser.parse_args()
    if args.self_test:
        if args.measurements or args.certificates:
            parser.error('self-test takes no files')
        self_test(); return
    if not args.measurements or not args.certificates:
        parser.error('two JSON files are required')
    with open(args.measurements, encoding='utf-8') as f:
        measurements = json.load(f)
    with open(args.certificates, encoding='utf-8') as f:
        certificates = json.load(f)
    print('verified certificates:', verify(measurements, certificates))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError) as exc:
        print('verification failed:', str(exc), file=sys.stderr)
        sys.exit(1)