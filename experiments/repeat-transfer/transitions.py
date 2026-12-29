"""Walk unused directed edges, checking against the separate run-composition algorithm."""
from collections import defaultdict
from itertools import pairwise,product

from verify_edges import alternatives

CAP = 200_000


def edges(seq):
    counts = [0]*4
    for a,b in pairwise(seq):
        counts[2*a+b] += 1
    return tuple(counts)


def trails(bits, left, right, limit=CAP):
    # Each edge of the same type is indistinguishable. The last edge
    # must end at the fixed right neighbour. Every valid path occurs once.
    counts = list(edges((left,*bits,right)))
    answer = set()
    path = []
    def visit(last):
        if len(path)==len(bits):
            if counts[2*last+right]==1:
                assert sum(path)==sum(bits)
                answer.add(tuple(path))
                if len(answer)>limit:
                    raise OverflowError("too many run patterns")
            return
        for x in (0,1):
            i = 2*last+x
            if counts[i]:
                counts[i] -= 1
                path.append(x)
                visit(x)
                path.pop()
                counts[i] += 1
    visit(left)
    assert tuple(bits) in answer
    return answer


def checked(bits,left,right):
    out = trails(bits,left,right)
    assert out == alternatives(bits,left,right,limit=CAP)
    return out


if __name__=="__main__":
    total = 0
    for size in range(1,9):
        for l,r in product(range(2),repeat=2):
            classes = defaultdict(set)
            for s in product(range(2),repeat=size):
                classes[(sum(s),edges((l,*s,r)))].add(s)
            for group in classes.values():
                for s in group:
                    assert checked(s,l,r)==group
                    total += 1
    print("Both algorithms match direct enumeration on",total,"inputs.")
    try:
        trails((0,1,0),0,0,1)
    except OverflowError:
        print("The limit guard fired.")
    else:
        raise AssertionError
