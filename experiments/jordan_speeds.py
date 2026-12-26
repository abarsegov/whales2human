"""N29. Pinned C5 geometry with measured speed distributions as sensitivity inputs."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jordan_donors import donors, jordan, jc, ROOT

SEED = 26122629


def factors(p, inputs, d, first, primary_only):
    table, (ix, n), _ = inputs
    home = np.repeat(p.rec, 2)[first]
    # First average over the eligible model times. Then give one vote to each track.
    ms = np.stack([np.mean(table[row[:m]]**2, axis=0) for row, m in zip(ix, n)])
    mean, top = ms[home].mean(axis=0).reshape(2, 2).sum(axis=1) / 2
    strongest = 1.5**2 * top
    daily = Counter(d.dates)
    weights = np.array([1 / daily[key] for key in d.dates])
    weights /= weights.sum()
    major = Counter(d.sites.tolist()).most_common(1)[0][0]
    other = np.flatnonzero(d.sites != major)
    second = d.across**2
    spec = {"reserved": (strongest, second.mean())}
    if not primary_only:
        spec.update(heading=(strongest, .5*np.mean(d.total**2)),
                    equalDay=(strongest, weights @ second),
                    outside=(strongest, second[other].mean()),
                    top=(top, second.mean()), mean=(mean, second.mean()))
    k = {}
    for key, (water, measured) in spec.items():
        if not 0 <= water < measured:
            raise ValueError(f"{key} impossible variance allocation {water}, {measured}")
        k[key] = np.sqrt(1-water/measured)
        print(key, "water second, donor second, residual scale", jc.fmt([water, measured, k[key]]))
    return k, weights, other


def draw(p, inputs, d, waterfile, speedfile, mode):
    assert (jc.N,jc.SEED,jc.BATCH) == (12000,261226,120)
    n, b = jc.N, jc.BATCH
    rng = np.random.default_rng(jc.SEED)
    donor_rng = np.random.default_rng(SEED)
    sensitivity_rng = np.random.default_rng(SEED + 1)
    table, rec_near, run_near = inputs
    beta = np.radians(p.g)
    leg = np.repeat(p.rec, 2)
    dep = p.dep[leg]
    ntrack, nleg, nrec = p.track.max()+1, len(p.g), len(p.rec_keys)
    runs = len(p.b)
    kept = np.delete(np.arange(runs), p.b.argmax())
    keys, first = np.unique(p.track, return_index=True)
    np.testing.assert_array_equal(keys, np.arange(ntrack))
    ref = beta[first]
    rotation = ref[p.track] - beta
    cos, sin = np.cos(rotation), np.sin(rotation)
    k, weights, other = factors(p, inputs, d, first, mode == "main")
    if mode == "audit":
        import jordan_speed_audit as independent
        w, m = independent.audit(p, waterfile, speedfile)
        np.testing.assert_allclose(k["reserved"], np.sqrt(1-w/m), atol=1e-13, rtol=0)
        np.testing.assert_allclose(m, np.mean(d.across**2), atol=1e-13, rtol=0)
    observed, scores, quartiles = [], defaultdict(list), defaultdict(list)
    worst = np.zeros(2)
    validation = []

    def angles(size):
        return rng.uniform(0, 2*np.pi, size=(b, size))

    def ratio(m):
        return (m @ p.a) / (m @ p.b)

    for _ in range(n // b):
        # Preserve every draw in C5, including those only used by its controls.
        boot = rng.multinomial(runs, np.full(runs, 1/runs), size=b)
        omit = np.zeros_like(boot)
        omit[:, kept] = rng.multinomial(runs-1, np.full(runs-1, 1/(runs-1)), size=b)
        observed.append(np.column_stack((ratio(boot), ratio(omit))))
        q = beta + angles(p.dep.max()+1)[:, dep]
        rel = np.sin(angles(ntrack)[:, p.track] - q)
        error = rng.normal(size=(b, ntrack))[:, p.track]
        width = np.exp(.6*rng.normal(size=(b, ntrack)))[:, p.track]
        v = jc.draw_water(rng, table, rec_near)
        jc.draw_water(rng, table, run_near)
        angles(nleg)
        rng.normal(size=error.shape)
        rng.normal(size=width.shape)
        common = np.sin(angles(nrec)[:, leg] - q)
        mean = jc.project(v[:, leg, 0], v[:, leg, 1], q)
        top = jc.project(v[:, leg, 2], v[:, leg, 3], q)
        water = 1.5 * top
        index = donor_rng.integers(len(d.across), size=(b,ntrack))
        sign = donor_rng.choice([-1.,1.], size=(b,ntrack))

        def rotated(idx):
            return sign[:,p.track] * (cos*d.across[idx][:,p.track] + sin*d.along[idx][:,p.track])

        swim = rotated(index)
        scaled = k["reserved"] * swim
        distance = np.clip(8000*width, 300, 10000)

        def case(key, vel, dist=distance):
            nonlocal worst
            rate = jc.DEG*vel/dist + error*p.se
            for suffix, z in (("F",np.clip(rate/p.se,-3,3)), ("S",jc.signs(vel)*abs(p.z))):
                y = p.c*z[:,::2]*z[:,1::2]
                ratios = jc.summarize(p,y,boot,omit)
                scores[key+"-"+suffix].append(ratios)
                if mode == "audit" and key=="reserved":
                    dif = independent.check(p, beta, d.across[index], d.along[index], sign, ref,
                                            k["reserved"], scaled, y, boot, omit, ratios)
                    worst = np.maximum(worst, dif)
            quartiles[key].append(np.percentile(abs(rate), [25,50,75], axis=1).T)

        case("C5", rel+water)
        case("reserved", scaled+water)
        if mode == "audit":
            np.testing.assert_allclose(scaled[:,first], k["reserved"]*sign*d.across[index],
                                       atol=1e-13, rtol=0)
            for codes in [index, sign]:
                np.testing.assert_array_equal(codes[:,p.track][:,first], codes)
            validation.append(np.array([(scaled[:,first]**2).mean(), (water[:,first]**2).mean(),
                                        ((scaled+water)[:,first]**2).mean()]))
        if mode == "stress":
            case("still", swim)
            case("common", common)
            case("unscaled", swim+water)
            case("heading", k["heading"]*rel*d.total[index][:,p.track]+water)
            day_index = sensitivity_rng.choice(len(weights), size=index.shape, p=weights)
            case("equalDay", k["equalDay"]*rotated(day_index)+water)
            case("outside", k["outside"]*rotated(sensitivity_rng.choice(other,size=index.shape))+water)
            case("top", k["top"]*swim+top)
            case("mean", k["mean"]*swim+mean)
            case("scaledRange", scaled+water, np.clip(8000*np.median(d.total)*width,300,10000))
            case("donorRange", scaled+water, d.dist[index][:,p.track])
    if mode=="audit":
        print("worst rotation and score differences", *worst)
        assert max(worst)<1e-12
        print("realized swimming, current and sum second moments", jc.fmt(np.mean(validation,axis=0)))
    return (np.concatenate(observed), {k:np.concatenate(x) for k,x in scores.items()},
            {k:np.median(np.concatenate(v),axis=0) for k,v in quartiles.items()})

def report(p, obs, scores, quartiles):
    receipt = (ROOT/"jordan-current.txt").read_text(encoding="utf-8").splitlines()
    print("worlds", jc.N, "donor seed", SEED)
    def se(a):
        return np.sqrt(a*(1-a)/jc.N)
    print("scenario fixed paired MCse omit MCse paired-minus-C5 diffSE delta025 delta975 Q25 Q50 Q75 fit")
    for name, vals in scores.items():
        key, kind = name.split("-")
        fixed, full, drop = vals.T
        hit, deleted = full >= obs[:,0], drop >= obs[:,1]
        a, b = hit.mean(), deleted.mean()
        difference = hit.astype(float) - (scores["C5-"+kind][:,1] >= obs[:,0])
        delta = np.percentile(obs[:,0]-full, [2.5,97.5])
        base = (fixed>=p.obs).mean()
        extra = ""
        if kind == "F":
            q = quartiles[key]
            extra = jc.fmt(q) + (" yes" if np.all(abs(q/p.quartiles-1)<=.25) else " no")
        if key == "C5":
            original = next(r for r in receipt if r.startswith("top1.5-"+kind+" "))
            chk = [fixed.mean(), *np.percentile(fixed,[2.5,97.5]), base, (fixed >= obs[:,0]).mean(),
                   a, se(a), b, se(b), *delta]
            assert original == "top1.5-"+kind+" "+jc.fmt(chk)+" "+(extra or "- - - -"), original
        print(name, jc.fmt([base, a, se(a), b, se(b), difference.mean(),
                            difference.std(ddof=1)/np.sqrt(jc.N), *delta]), *([extra] if extra else []))
    if "still-F" in scores:
        for kind in ("F","S"):
            x, y = (scores[t+"-"+kind][:,0].mean() for t in ("still","common"))
            print(kind, "controls", jc.fmt([x,y]), "pass" if abs(x)<.01 and y>.15 else "FAIL")
            assert abs(x)<.01 and y>.15
            for case in ("scaledRange", "donorRange"):
                np.testing.assert_array_equal(scores[case+"-S"],scores["reserved-S"])


if __name__ == "__main__":
    mode, speedfile, waterfile = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    assert mode in ("main","stress","audit")
    d = donors(speedfile)
    p, inputs = jordan(waterfile)
    report(p, *draw(p,inputs,d,waterfile,speedfile,mode))
