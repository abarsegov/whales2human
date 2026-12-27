"""Independent check of the OMR-01 retrospective mirror schedule."""
import csv
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path


def reference(calls, tag, rate, left, right, issues):
    hz = Decimal(str(rate))
    assert hz in (Decimal('10'), Decimal('12.5'))
    assert isinstance(left, int) and isinstance(right, int) and left < right
    def floor_ticks(seconds):
        return int((Decimal(seconds) * hz).to_integral_value(rounding=ROUND_FLOOR))
    def ceil_ticks(seconds):
        return int((Decimal(seconds) * hz).to_integral_value(rounding=ROUND_CEILING))
    marks = set()
    with Path(calls).open(newline='', encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            if row['Tag'][2:] == tag[5:] and row['Focal'] == '0.0':
                tick = floor_ticks(row['TsTo'])
                if left <= tick < right:
                    marks.add(tick)
    seq = sorted(marks)
    out = {}
    for t in issues:
        assert isinstance(t, int) and left <= t < right and t in marks
        past = [x for x in seq if Decimal(6)*hz <= t-x <= Decimal(60)*hz][-4:]
        assert len(past) == 4
        assert past[-1]-past[0] >= Decimal(5)*hz
        assert all(b-a <= Decimal(15)*hz for a, b in zip(past, past[1:]+[t]))
        future = [x for x in seq if Decimal(6)*hz <= x-t <= Decimal(60)*hz][:4]
        if len(future) < 4:
            continue
        if future[-1]-future[0] < Decimal(5)*hz:
            continue
        if any(b-a > Decimal(15)*hz for a, b in zip([t]+future, future)):
            continue
        assert future[0] > t + ceil_ticks('5.5') - 1
        assert past[-1] + ceil_ticks('5.5') - 1 < t
        assert t-(future[0]-t)+ceil_ticks('5.5')-1 < t
        out[t] = (future[-1]-t, future[0]-t)
    return out


def fixture():
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/'s.csv'
        def write(times):
            with path.open('w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['Tag', 'Focal', 'TsTo'])
                for time in times:
                    w.writerow(['sw090a', '0.0', str(time)])
                w.writerow(['sw090a', '1.0', '106'])
                w.writerow(['sw091a', '0.0', '106'])
        for rate in (10., 12.5):
            hz = Decimal(str(rate))
            tick = lambda x: int(Decimal(str(x))*hz)
            write([60, 70, 80, 90, 94.1, 100, 105.9, 106, 108, 110, 115, 115])
            assert reference(path, 'sw15_090a', rate, 0, tick(200), [tick(100)]) == {tick(100): (tick(15), tick(6))}
            assert reference(path, 'sw15_090a', rate, 0, tick(115), [tick(100)]) == {}
            write([60, 70, 80, 90, 100, 106, 107, 108, 109])
            assert reference(path, 'sw15_090a', rate, 0, tick(200), [tick(100)]) == {}
            write([60, 70, 80, 100, 106, 108, 110, 115])
            try:
                reference(path, 'sw15_090a', rate, 0, tick(200), [tick(100)])
            except AssertionError:
                pass
            else:
                raise AssertionError('missing past marks accepted')


if __name__ == '__main__':
    fixture()
    print('omr_check: synthetic fixtures passed')
