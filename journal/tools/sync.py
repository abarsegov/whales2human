"""Merge the project's main into our open pull request branches.

    python3 -I journal/tools/sync.py WORKDIR            merge, check, push
    python3 -I journal/tools/sync.py WORKDIR --dry      merge and check only
    python3 -I journal/tools/sync.py WORKDIR --all      merge also where it is not needed

A branch that still merges cleanly is left alone. The maintainer merges the very commit that was reviewed (REVIEW.md), so every new
commit of ours can cost a review. Before 2026-12-24, 03:55 UTC, all branches were renewed at every run, 12 times in one night.

A branch that builds on another open one is not touched before that one is merged. The maintainer asked for this on 2026-12-24: such a
branch cannot be merged earlier anyway, and five of them had been read again only because main was merged in. Keep a merged parent in the
list as long as a branch names it.

LOG.md, SOURCES.md and the other shared tables grow at the end, so almost every merge conflicted there. settle.py keeps our entries at
quiet places instead. A conflict that is left is solved by keeping every line of main and adding ours. The script stops at a branch, without pushing, if main would lose a line or if one of
our edits replaced a line of main, because that needs a person."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import settle  # noqa: E402

MAIN = "https://github.com/DenisSergeevitch/whales2human"
# branch: (pull request, branches it builds on)
BRANCHES = {                                                                # merged and taken out: #1254 to #1257, #1522, #1523, #1613, #1614, #1782, #1977, #1978, #2038, #2069, #2097, #2122, #2135, #1976, #1979, #2558, #2559, #2560, #2564, #2666, #2719
    "claude/aeon-new-recorders": (2022, None),
    "claude/shared-reach": (2150, None),
    "claude/opposite-ways": (2158, "claude/shared-reach"),
    "claude/gulf-course": (2233, "claude/aeon-new-recorders"),
    "claude/pace-by-day": (2273, "claude/gulf-course"),
    "claude/range-fix": (2272, None),
    "claude/own-pace": (2310, "claude/aeon-new-recorders"),
    "claude/own-course": (2311, "claude/gulf-course", "claude/own-pace"),
    "claude/who-leads": (2325, "claude/pace-by-day"),
    "claude/forecast-table": (2331, "claude/range-fix", "claude/who-leads"),
    "claude/gulf-again": (2388, "claude/own-course"),
    "claude/company-pace": (2389, "claude/gulf-again"),
    "claude/repeated-recordings": (2700, None),
    "claude/who-comes-first": (2787, None),
    "claude/turned-whale": (2788, None),
    "claude/near-and-quiet": (2859, None),
    "claude/third-whale": (2868, None),
    "claude/known-whale": (2903, None),
    "claude/recounted-from-sound": (0, None),
}
TRAILER = ("\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv")
# text of ours that is on main already: a branch may change it on purpose
OUR_PAGES = ("discoveries/shared-pace-north.md", "discoveries/shared-course.md", "discoveries/shared-depth.md", "theories/failed/neighbour-clicks.md")
OUR_LINES = ("- **Checked for these:** [size and SHA-256 of the 611 recordings", "*Reviewed 2026-12-23 on [#2022](", "| [SADEON](", "| [At some sites whales heard within hours click at a similar pace", "| [Hunting whales share a depth, at one site]", "- For [shared course](", "| [Hunting whales tend to share a course, at one site]", "| [Hunting whales tend to share a course, at two sites]")
CONFLICT = re.compile(r"<<<<<<< [^\n]*\n(.*?)\|\|\|\|\|\|\| [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n", re.S)


def git(where, *a, check=True):
    r = subprocess.run(["git", "-C", str(where), *a], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(a)}\n{r.stdout}{r.stderr}")
    return r


def by_row(ours, base, main):
    """rows of the discovery table, merged one by one and inside a row word by word. None if that is not possible"""
    key = lambda x: (re.search(r"\]\(((?:discoveries|theories)/[^)]*)\)", x) or [None, None])[1]
    if not all(x.startswith("| ") and key(x) for x in ours + base + main):
        return None
    A, B, C = ({key(x): x for x in v} for v in (ours, base, main))
    out = []
    for k in [*C, *[k for k in A if k not in C]]:
        a, b, c = A.get(k), B.get(k), C.get(k)
        if b is not None and (a is None or c is None):
            return None                                                    # a row was removed on one side
        if a is not None and c is not None and a != c and a != b and c != b:
            if b is None:
                return None
            with tempfile.TemporaryDirectory() as d:
                f = [Path(d) / n for n in "abc"]
                for q, x in zip(f, (a, b, c)):
                    q.write_text("\n".join(re.split(r"(?<= )", x)) + "\n")
                r = subprocess.run(["git", "merge-file", "-p", *map(str, f)], capture_output=True, text=True)
            if r.returncode:
                return None                                                # both changed the same words
            out.append(r.stdout.replace("\n", ""))
        else:
            out.append(c if a is None or a == b else a)
    return out


def union(where, name):
    trouble = []

    def solve(m):
        ours, base, main = (m.group(k).split("\n")[:-1] for k in (1, 2, 3))
        if name == "README.md" and (rows := by_row(ours, base, main)) is not None:
            return "\n".join(rows) + "\n"
        gone = [x for x in base if x.strip() and x not in ours]
        both = [x for x in gone if x not in main]                           # changed on both sides, fine only if the change is the same
        same = [x for x in ours if len(x) > 60 and x in main and x not in base]     # short lines such as code fences may repeat
        trouble.extend([x for x in gone if x in main] + (both if len(both) > len(same) else []))
        rows = all(x.startswith("|") for x in ours + main if x)                     # inside a table there must be no blank line
        blank = not rows and ("" in ours or name == "DISCOVERY_REVIEWS.md")
        keep = [x for x in ours if x not in base and x not in same or (blank and x == "")]
        keep = [x for x in keep if x or blank]
        main = [x for x in main if x or not rows]
        while keep and keep[0] == "":
            keep.pop(0)
        return "\n".join(main + ([""] if blank and keep and main and main[-1] else []) + keep) + "\n"
    p = Path(where) / name
    p.write_text(CONFLICT.sub(solve, p.read_text()))
    return trouble


def again(where, name, ref, bases):
    """With two common ancestors git first merges those and can leave their conflicts inside ours. Then merge the file by the newer one alone."""
    if len(bases) < 2:
        return
    new = max(bases, key=lambda b: int(git(where, "show", "-s", "--format=%ct", b).stdout))
    with tempfile.TemporaryDirectory() as d:
        parts = []
        for say, c in (("ours", "HEAD"), ("base", new), ("main", ref)):
            r = git(where, "show", f"{c}:{name}", check=False)
            if r.returncode:                                                # not in all three, leave it as git made it
                return
            parts.append(Path(d) / say)
            parts[-1].write_text(r.stdout)
        subprocess.run(["git", "merge-file", "--diff3", "-L", "ours", "-L", "base", "-L", "main", *map(str, parts)], capture_output=True)
        (Path(where) / name).write_text(parts[0].read_text())


def record(name, x):
    """what a row or an entry is about, None for any other line. Two lines about the same thing are two versions of one row"""
    if name in ("README.md", "discoveries/README.md", "theories/failed/README.md", "theories/current/README.md"):
        m = re.match(r"\| \[.*?\]\(([a-z0-9/-]+\.md)\) \|", x)
    elif name in ("LOG.md", "SOURCES.md"):
        m = re.match(r"\| (2026-\d\d-\d\d) \|", x) and re.search(r"\[(T-\d+ · [^\]]*)\]", x) or re.match(r"\| (T-\d+ · [^|]*)\|", x)
        return m and (x[:12], m.group(1))
    elif name == "DISCOVERY_REVIEWS.md":
        m = re.match(r"\*Reviewed (\S+ (?:on|in) \[#\d+\])", x)
    else:
        return x[:34] if len(x) > 60 and not x.startswith("|") else None      # a page: two versions of a paragraph below each other
    return m and m.group(1)


def twice(where, ref):
    """rows that a merge left in two versions, unless main has them so"""
    out = []
    for name in git(where, "diff", "--cached", "--name-only", "HEAD", "--", "*.md").stdout.split():
        p = Path(where) / name
        if not p.exists() or name == "experiments/README.md":
            continue
        known, seen, last = set(git(where, "show", f"upstream/main:{name}", check=False).stdout.split("\n")), {}, None
        for x in p.read_text().split("\n"):
            k = record(name, x)
            table = name.endswith("README.md") or name in ("LOG.md", "SOURCES.md", "DISCOVERY_REVIEWS.md")
            before = seen.get(k) if table else last if last and record(name, last) == k else None
            if k and before is not None and not (x in known and before in known):
                out.append(f"two versions in {name}: {x[:110]}")
            if k:
                seen[k] = x
            last = x if x else last
    return out


def merge(where, ref, message):
    bases = git(where, "merge-base", "--all", "HEAD", ref).stdout.split()
    git(where, "-c", "merge.conflictStyle=diff3", "merge", "--no-commit", "--no-ff", ref, check=False)
    trouble = []
    for f in git(where, "diff", "--name-only", "--diff-filter=U").stdout.split():
        if not settle.rebuild(where, f, ref):
            again(where, f, ref, bases)
            trouble += union(where, f)
    git(where, "add", "-A")
    if trouble or git(where, "grep", "-nE", "^(<<<<<<<|>>>>>>>|[|]{7})( |$)", "--", "*.md", check=False).stdout:
        return trouble or ["conflict markers left"]
    double = twice(where, ref)
    if double:
        return double
    if git(where, "status", "--porcelain").stdout or git(where, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).stdout:
        git(where, "commit", "-qm", message + TRAILER)
    return []


def needed(where, b, parents):
    """does the branch conflict with main, or lack work of a branch it builds on?"""
    if git(where, "merge-tree", "--write-tree", "upstream/main", b, check=False).returncode:
        return True
    return any(git(where, "rev-list", "--no-merges", "-n", "1", x, "--not", b, "upstream/main").stdout for x in parents)


def missing(where, before):
    """lines that main gained since this branch last met it and that the merge does not have. Rows that we change on purpose were in main before"""
    base = git(where, "merge-base", before, "upstream/main").stdout.strip()
    out = []
    for name in git(where, "diff", "--name-only", "--diff-filter=d", base, "upstream/main", "--", "*.md", *(f":!{f}" for f in OUR_PAGES)).stdout.split():
        gained = [x[1:] for x in git(where, "diff", "-U0", base, "upstream/main", "--", name).stdout.split("\n") if re.match(r"\+(?!\+\+)\s*\S", x)]
        have = set((Path(where) / name).read_text().split("\n")) if (Path(where) / name).exists() else set()
        out += [f"{name}: {x}" for x in gained if x not in have and not x.startswith(OUR_LINES)]
    return out


def main():
    work, dry = Path(sys.argv[1]).resolve(), "--dry" in sys.argv
    here = git(".", "rev-parse", "--show-toplevel").stdout.strip()
    git(here, "fetch", "-q", MAIN, "main:refs/remotes/upstream/main", "--force")
    git(here, "fetch", "-q", "origin")
    head = git(here, "rev-parse", "--short=8", "upstream/main").stdout.strip()
    numbers = git(here, "ls-remote", MAIN, *(f"refs/pull/{n}/head" for n, *_ in BRANCHES.values() if n > 0)).stdout
    done = set()
    for b, (n, *parents) in BRANCHES.items():
        where = work / b.split("/")[-1]
        if not where.exists():
            git(here, "worktree", "add", "-q", str(where), b)
        if git(where, "status", "--porcelain").stdout:
            print(f"#{n} {b}: uncommitted changes, skipped")
            continue
        git(where, "merge", "-q", "--ff-only", f"origin/{b}", check=False)
        if git(where, "merge-base", "--is-ancestor", b, "upstream/main", check=False).returncode == 0:
            print(f"#{n} {b}: merged into main, nothing to do")
            done.add(b)
            continue
        wait = [x for x in parents if x and x not in done]
        if wait and "--all" not in sys.argv:
            print(f"#{n} {b}: waits for {', '.join(wait)}, left alone")
            continue
        if "--all" not in sys.argv and not needed(where, b, [x for x in parents if x and x not in done]):
            if not dry:
                git(where, "push", "-q", "origin", b)
            print(f"#{n} {b}: merges cleanly into main {head}, left alone, {'pull request found' if f'refs/pull/{n}/' in numbers else 'NO PULL REQUEST'}")
            continue
        trouble, before = [], git(where, "rev-parse", "HEAD").stdout.strip()
        for ref in [*(x for x in parents if x and x not in done), "upstream/main"]:             # a branch it builds on may be behind main itself
            trouble += merge(where, ref, f"Merge main at {head}, all rows of main kept") or []
        lost = missing(where, before)
        if trouble or lost:
            print(f"#{n} {b}: NEEDS A PERSON, not pushed", *(t[:160] for t in (trouble + lost)[:5]), sep="\n    ")
            if git(where, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).stdout:
                git(where, "merge", "--abort")
            continue
        if not dry:
            git(where, "push", "-q", "origin", b)
        clean = git(here, "merge-tree", "--write-tree", "upstream/main", b, check=False).returncode == 0
        print(f"#{n} {b}: at main {head}, {'clean' if clean else 'STILL CONFLICTS'}, "
              f"{'pull request found' if f'refs/pull/{n}/' in numbers else 'NO PULL REQUEST'}")


if __name__ == "__main__":
    main()
