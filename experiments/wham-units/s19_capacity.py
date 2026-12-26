"""Peleng S19. Necessary capacity screen for W, using metadata only.

Run this file for synthetic checks. The module reads no manifests or audio.
It does not certify eligibility, identify a panel or make an allocation.
"""

from dataclasses import dataclass
from itertools import combinations_with_replacement, permutations


@dataclass(frozen=True)
class View:
    # Include all plausible links, even on rows with no candidate window.
    # Canonical, namespaced IDs. Use the SAME namespace for foreground and
    # control dates, across collections and on edited or reannotated copies.
    links: frozenset[tuple[str, str]]
    # Case-sensitive canonical acquisition chain or None for linkage only.
    chain: str | None = None
    development: bool = False
    external: bool = False


def components(views):
    """Transitive closure before any filtering. Return chain sets, no IDs."""
    views = list(views)
    parent = list(range(len(views)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner = {}
    for i, v in enumerate(views):
        if not v.links or not all(type(x) is bool for x in (v.development, v.external)):
            raise ValueError("missing links or ambiguous candidacy")
        if v.development or v.external:
            if not isinstance(v.chain, str) or not v.chain.strip():
                raise ValueError("candidate missing acquisition chain")
        for kind, value in v.links:
            if any(not isinstance(x, str) or not x.strip() for x in (kind, value)):
                raise ValueError("invalid link")
            # Never discard bridges merely because a view is ineligible.
            parent[root(i)] = root(owner.setdefault((kind, value), i))
    groups = {}
    for i, v in enumerate(views):
        dev, ext = groups.setdefault(root(i), (set(), set()))
        if v.development:
            dev.add(v.chain)
        if v.external:
            ext.add(v.chain)
    return [(frozenset(d), frozenset(e)) for d, e in groups.values()]


ROLES = ("first", "second", "development")
QUOTA = (12, 12, 16)


def deficits(masks, quota=QUOTA):
    """One bit per possible role. Count each component once in each union."""
    masks = tuple(masks)
    if any(type(m) is not int or not 0 <= m <= 7 for m in masks):
        raise ValueError("invalid role mask")
    if len(quota) != 3 or any(type(q) is not int or q < 0 for q in quota):
        raise ValueError("invalid quota")
    result = {}
    for subset in range(1, 8):
        roles = tuple(i for i in range(3) if subset & (1 << i))
        required = sum(quota[i] for i in roles)
        available = sum(bool(mask & subset) for mask in masks)
        if required > available:
            result[tuple(ROLES[i] for i in roles)] = required - available
    return result


def pair_deficits(groups, first, second):
    """Screen a hypothetical pair. No assignment or ranking is returned."""
    if not first or not second or first == second:
        raise ValueError("need two distinct chains")
    masks = [int(first in ext) + 2 * (second in ext) +
             4 * bool(dev - {first, second}) for dev, ext in groups]
    return deficits(masks)


def capacity_possible(views):
    groups = components(views)
    chains = sorted({c for _, ext in groups for c in ext}, key=str.encode)
    return any(not pair_deficits(groups, a, b) for a, b in permutations(chains, 2))


def _brute(masks, quota):
    # Independent reference. Each component is unused or takes one role.
    reachable = {(0, 0, 0)}
    for mask in masks:
        following = reachable.copy()
        for old in reachable:
            for j in range(3):
                if old[j] < quota[j] and mask & (1 << j):
                    new = list(old)
                    new[j] += 1
                    following.add(tuple(new))
        reachable = following
    return quota in reachable


def check():
    # All multisets of 0..6 components and 8 possible role masks.
    count = 0
    for n in range(7):
        for masks in combinations_with_replacement(range(8), n):
            for quota in ((1, 1, 2), (2, 2, 2)):
                assert (not deficits(masks, quota)) == _brute(masks, quota)
                count += 1

    def candidate(i, c):
        return View(frozenset({("parent", str(i))}), c, c == "D", c != "D")

    base = [candidate(i, c) for i, c in enumerate("A"*12 + "B"*12 + "D"*16)]
    assert capacity_possible(base)
    assert not capacity_possible(base[:-1])
    assert not capacity_possible(base[:-1] * 2)
    # Same count of views, same per-role marginals, one shared parent.
    shared = base[:12] + [candidate(0, "B")] + base[13:]
    assert not capacity_possible(shared)
    assert pair_deficits(components(shared), "A", "B") == {
        ("first", "second"): 1, ("first", "second", "development"): 1}
    # A surplus external component cannot repair a deficit on first + dev.
    collision = base[:24] + [candidate(0, "D")] + base[25:] + [candidate(40, "B")]
    assert len(components(collision)) == 40
    assert pair_deficits(components(collision), "A", "B") == {
        ("first", "development"): 1}
    assert not capacity_possible(collision)
    assert capacity_possible(collision + [candidate(41, "A")])
    # Rows on the two external chains cannot supply development slots.
    assert not capacity_possible(base[:24] + [
        View(v.links, "B", True, False) for v in base[24:]])
    # With three chains the first pair can fail while a later one works.
    assert capacity_possible(base + [candidate(50, "0")])
    # Unselected control, date ambiguity, repeat and copy flags bridge
    # otherwise disjoint candidates, even across collections.
    for kind in ("date", "group", "animal", "deployment", "event", "pcm", "excerpt"):
        links = [View(frozenset({("parent", str(i)), (kind, "shared")}))
                 for i in (0, 12)]
        assert not capacity_possible(base + links)
        assert not capacity_possible(reversed(base + links))
    # Two dates on a noncandidate bridge + a foreground on each date.
    bridge = [View(frozenset({("parent", str(i)), ("date", date)}))
              for i, date in ((0, "day1"), (24, "day2"))]
    assert capacity_possible(base + bridge)
    assert not capacity_possible(base + bridge + [
        View(frozenset({("date", "day1"), ("date", "day2")}))])
    assert not capacity_possible([])
    for bad in (View(frozenset()), View(base[0].links, None, True, False)):
        try:
            components([bad])
        except ValueError:
            continue
        raise AssertionError("malformed view accepted")
    print(f"PASS {count} exhaustive comparisons and fixed synthetic linkage cases")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    check()
