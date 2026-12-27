from fractions import Fraction
from itertools import product


def bounds(rows):
    real_total = control_total = real_echo = control_echo = 0
    real_only = both = control_only = 0
    for origin, real, control in rows:
        if origin not in ('echo', 'direct', 'unknown') or type(real) is not bool or type(control) is not bool:
            raise ValueError('invalid row')
        real_total += real
        control_total += control
        if origin == 'echo':
            real_echo += real
            control_echo += control
        elif origin == 'unknown':
            if real and control:
                both += 1
            elif real:
                real_only += 1
            elif control:
                control_only += 1
    if not real_total or not control_total:
        raise ValueError('empty arm')
    candidates = [
        Fraction(real_echo + r + b, real_total) - Fraction(control_echo + c + b, control_total)
        for r, b, c in product((0, real_only), (0, both), (0, control_only))
    ]
    return min(candidates), max(candidates)


def _brute(rows):
    nr = sum(r for _, r, _ in rows)
    nc = sum(c for _, _, c in rows)
    if not nr or not nc:
        raise ValueError('empty arm')
    unknowns = sum(o == 'unknown' for o, _, _ in rows)
    values = []
    for completion in product((0, 1), repeat=unknowns):
        it = iter(completion)
        er = ec = 0
        for origin, real, control in rows:
            echo = next(it) if origin == 'unknown' else int(origin == 'echo')
            er += echo * real
            ec += echo * control
        values.append(Fraction(er, nr) - Fraction(ec, nc))
    return min(values), max(values)


def _selftest():
    choices = list(product(('echo', 'direct', 'unknown'), (False, True), (False, True)))
    for size in range(5):
        for rows in product(choices, repeat=size):
            try:
                expected = _brute(rows)
            except ValueError:
                try:
                    bounds(rows)
                except ValueError:
                    continue
                raise AssertionError('empty arm accepted')
            assert bounds(iter(rows)) == expected, rows
    print('ecm_verify: grouped bounds match exhaustive completions')


if __name__ == '__main__':
    _selftest()
