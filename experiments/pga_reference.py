"""Independent exact paired-audit moments; input is a local catalogue path."""
from fractions import Fraction as F
from itertools import combinations
import sys
import gqa_check


def q(v):
    return v[1] * v[2] - v[0] * v[3]


def bilinear(a, b):
    return a[1]*b[2] + a[2]*b[1] - a[0]*b[3] - a[3]*b[0]


def reference(path, mask, omit=''):
    if mask not in ('switch', 'repeat', 'mixed'):
        raise ValueError('unknown mask')
    truth = [0]*4
    visible = [0]*4
    classes = [[], []]
    for number, (tag, block) in enumerate(gqa_check.blocks(path), 1):
        if tag == omit:
            continue
        bits = [item[1] for item in block]
        for a, b in zip(bits, bits[1:]):
            truth[2*a+b] += 1
        kept = [0]
        hide_change = mask == 'switch' or (mask == 'mixed' and number % 2 == 1)
        for i in range(1, len(block)-1):
            if (bits[i-1] != bits[i]) != hide_change:
                kept.append(i)
        if len(block) > 1:
            kept.append(len(block)-1)
        for a, b in zip(kept, kept[1:]):
            d = [0]*4
            for j in range(a+1, b+1):
                d[2*bits[j-1]+bits[j]] += 1
            edge = 2*bits[a]+bits[b]
            visible[edge] += 1
            d[edge] -= 1
            classes[int(bits[a] == bits[b])].append((block[b][0]-block[a][0], d))
    groups = []
    for items in classes:
        items.sort(key=lambda item: item[0], reverse=True)  # stable duration ties
        for start in range(0, len(items), 8):
            ds = [d for _, d in items[start:start+8]]
            ds += [[0]*4 for _ in range(8-len(ds))]
            groups.append(ds)
    mean = [visible[k] + sum(d[k] for group in groups for d in group) for k in range(4)]
    assert mean == truth
    var_local = F(0)
    var_e = F(0)
    total_cov = [[F(0) for _ in range(4)] for _ in range(4)]
    self_cross = F(0)
    mean_correction = F(0)
    perm = (3, 2, 1, 0)
    sign = (-1, 1, 1, -1)
    for ds in groups:
        group_mean = [sum(d[k] for d in ds) for k in range(4)]
        vals = []
        zs = []
        cs = []
        for i, j in combinations(range(8), 2):
            z = [7*(4*(ds[i][k]+ds[j][k])-group_mean[k]) for k in range(4)]
            diff = [ds[i][k]-ds[j][k] for k in range(4)]
            c = 12*q(diff)
            zs.append(z)
            cs.append(c)
            vals.append(7*bilinear(mean, z) + q(z) - 49*c)
        av = F(sum(vals), 28)
        var_local += (F(sum(v*v for v in vals), 28)-av*av)/49**2
        cov = [[F(sum(z[i]*z[j] for z in zs), 28) for j in range(4)] for i in range(4)]
        for i in range(4):
            for j in range(4):
                total_cov[i][j] += cov[i][j]
                self_cross += sign[i]*sign[j]*cov[i][j]*cov[perm[i]][perm[j]]
        var_e += (cov[0][0]+2*cov[0][3]+cov[3][3])/49
        mean_correction += F(sum(q(z) for z in zs), 28*49) - F(sum(cs), 28)
    cross = sum(sign[i]*sign[j]*total_cov[i][j]*total_cov[perm[i]][perm[j]]
                for i in range(4) for j in range(4))
    var_q = var_local + (cross-self_cross)/(2*49**2)
    mean_q = F(q(mean)) + mean_correction
    assert mean_q == q(truth)
    return tuple(truth), mean_q, var_q, var_e


if __name__ == '__main__':
    for m in ('switch', 'repeat', 'mixed'):
        table, avg, vq, ve = reference(sys.argv[1], m)
        print(m, table, 'mean_Q', avg, 'variance_Q', vq, 'variance_E', ve)
