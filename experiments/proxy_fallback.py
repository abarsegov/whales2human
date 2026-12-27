"""SP-02. Two complete finite laws at fixed common and private error rates."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

from state_proxy import BITS, N, E, G, HORIZONS, channel, joint, rate, risk, data, standardize

ALL = range(1, N+1)
EARLY = range(1, 61)
LATE = range(61, N+1)
PAIRS = list(product(BITS, repeat=2))


def natural():
    """Marginalize L in H(-1). K is one noisy summary just before first emission."""
    h = joint(-1)
    law = {(d, k, a): sum(h[d, l, a]*channel(l, k, G) for l in BITS)
           for d in ALL for k, a in PAIRS}
    assert sum(law.values()) == 1
    return law


def forward(law):
    """Draw (K,J) first, then an emission E given K,J. X,Z only depend on K."""
    mass = {(k, a): sum(law[d, k, a] for d in ALL) for k, a in PAIRS}
    tail = {(k, a): sum(law[d, k, a] for d in LATE) for k, a in PAIRS}
    early = {(k, a): 1-tail[k, a]/mass[k, a] for k, a in PAIRS}
    assert all(0 < p < 1 for p in early.values())
    # Define the K,J prior by summing over the two possible emissions.
    prior, propensity = {}, {}
    for k, j in product(BITS, LATE):
        parts = [mass[k, a]*law[j, k, a]/tail[k, a] for a in BITS]
        prior[k, j] = sum(parts)
        propensity[k, j] = parts[1]/prior[k, j]
    assert sum(prior.values()) == 1 and all(0 < q < 1 for q in propensity.values())
    print("Emission probability bounds %.9f %.9f" %
          (min(propensity.values()), max(propensity.values())))

    observed, early_mass, exposed, risks = (defaultdict(F) for _ in range(4))
    for (k, j), p in prior.items():
        for a in BITS:
            prob = p*(propensity[k, j] if a else 1-propensity[k, j])
            # Normally the signal arrives exactly when emitted.
            early_mass[k, a] += prob
            observed[j, k, a] += prob*(1-early[k, a])
            if a:
                # Keep both the activity and the latent fallback among *emitters*.
                exposed[k] += prob
                for h, receipt in product(HORIZONS, BITS):
                    risks[h, k, receipt] += prob*(1 if j <= h else early[k, receipt])
    for k, a in PAIRS:
        assert early_mass[k, a] == mass[k, a]
        for d in EARLY:
            observed[d, k, a] = early_mass[k, a]*law[d, k, a]/mass[k, a]
    assert observed == law and sum(observed.values()) == 1
    return observed, exposed, risks


def compare_atoms(twin):
    """Compare each complete observed atom, retaining both readings even on quiet days."""
    h = joint(-1)
    total, atoms, expanded = F(0), 0, 0
    for d in ALL:
        # Given D, all subsequent opportunities have the parent lag probabilities.
        # Draw from the planned J on survival in the twin.
        times = [t for t in (150, 300, 450, 600) if t < d]
        future = {(): F(1)}
        for t in times:
            p = rate(d-t)
            future = {path+(a,): mass*(p if a else 1-p)
                      for path, mass in future.items() for a in BITS}
        assert sum(future.values()) == 1
        for a in BITS:
            target = (rate(d) if a else 1-rate(d))/N
            expanded_initial = {}
            for x, z in PAIRS:
                first = sum(h[d, l, a]*channel(l, k, G)*channel(k, x, E)*channel(k, z, E)
                            for l, k in PAIRS)
                other = sum(twin[d, k, a]*channel(k, x, E)*channel(k, z, E) for k in BITS)
                expanded_initial[x, z] = first, other
            for path, p_j in future.items():
                p_d = F(1)
                for t, v in zip(times, path):
                    prob = min(F(1), F(2, 7)+F(d-t, 420))/8
                    p_d *= prob if v else 1-prob
                atom = F(0)
                for first, other in expanded_initial.values():
                    lhs, rhs = first*p_d, other*p_j
                    assert lhs == rhs and lhs > 0
                    atom += rhs
                    expanded += 1
                assert atom == target*p_d
                total += atom
                atoms += 1
    assert total == 1 and (atoms, expanded) == (23700, 94800)
    print("Original atoms, with X and Z, total mass", atoms, expanded, total)


def main():
    if not __debug__:
        raise ValueError("Enable assertions")
    law = natural()
    observed, exposed, risks = forward(law)
    compare_atoms(observed)
    print("Horizon, K or pooled, H received and blocked, rival received and blocked,"
          " H and rival effects (pp)")
    initial = joint(-1)
    for h in HORIZONS:
        print("H effects within L (pp)", h, *(f"{float(100*(initial_rate(h,l,1)-initial_rate(h,l,0))):+.8f}"
                                              for l in BITS))
        rows = []
        for k in BITS:
            # K is noisy in H. Weights here are among emitters in K.
            post = [sum(initial[d, l, 1] for d in ALL)*channel(l, k, G)/exposed[k] for l in BITS]
            assert sum(post) == 1
            orig = [sum(post[l]*initial_rate(h, l, r) for l in BITS) for r in (1, 0)]
            alt = [risks[h, k, r]/exposed[k] for r in (1, 0)]
            # Second derivation. A quiet first minute, then the emitter tail on survival.
            quiet = sum(law[d, k, 0] for d in EARLY)/sum(law[d, k, 0] for d in ALL)
            later = sum(law[d, k, 1] for d in LATE if d <= h)/sum(law[d, k, 1] for d in LATE)
            assert alt[1] == quiet+(1-quiet)*later
            direct = sum(law[d, k, 1] for d in range(1, h+1))/exposed[k]
            assert alt[0] == orig[0] == direct
            rows.append(orig+alt)
            describe(h, str(k), orig+alt)
        pooled = [sum(exposed[k]*rows[k][j] for k in BITS)/sum(exposed.values())
                  for j in range(4)]
        describe(h, "all", pooled)
        assert pooled[0] == risk(data(-1, h), 1) and pooled[1] == standardize(data(-1, h))
        assert pooled[0] > pooled[1] and pooled[2] < pooled[3]
    print("Both horizons have opposite pooled signs.")


def initial_rate(h, state, a):
    n, y = data(-1, h)[state, a]
    return y/n


def describe(h, k, row):
    received, blocked, r, b = row
    print(h, k, *(f"{float(v):.10f}" for v in row),
          f"{float(100*(received-blocked)):+.8f} {float(100*(r-b)):+.8f}")


if __name__ == "__main__":
    main()
