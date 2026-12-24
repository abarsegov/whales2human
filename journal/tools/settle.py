"""Move our records in the shared files away from the places where everybody adds theirs.

    python3 -I settle.py choose OLD_COMMIT        find quiet places on main and write places.json
    python3 -I settle.py move WORKTREE [...]      move our rows and sections there (the branch must contain main)

GitHub reports a conflict when two branches add lines at the same spot, usually the end of a file. Our text stays word for word the same.
Every pull request has its own spot, at least 12 lines long, where main did not change since OLD_COMMIT."""
import json
import re
import subprocess
import sys
from pathlib import Path

PLACES = Path(__file__).with_name("places.json")
NEW = {"claude/dive-in-step": 90014, "claude/depth-elsewhere": 90015, "claude/gulf-of-mexico-pace": 90016, "claude/crowd-pace": 90017}          # branches without a pull request number yet
PRS = (1254, 1255, 1256, 1257, 1522, 1523, 1613, 1614, 0, 1, 2, 3)          # 0 to 3 are spare places for later pull requests


def git(where, *a):
    return subprocess.run(["git", "-C", str(where), *a], capture_output=True, text=True, check=True).stdout


def kind(name, line):
    """which list a line belongs to, None if it is not an entry"""
    if name == "DISCOVERY_REVIEWS.md":
        return "review" if line.startswith("*Reviewed 2026-12-2") else None
    if name == "experiments/README.md":
        return "section" if line.startswith("## ") else None
    if not line.startswith("| "):
        return None
    if name == "LOG.md":
        return "dated" if re.match(r"\| 2026-\d\d-\d\d \|", line) else "live" if re.match(r"\| (T-?\d+|NEW)", line) else None
    if name == "SOURCES.md":
        return "use" if re.match(r"\| 2026-\d\d-\d\d \| @", line) else None
    return "row" if re.match(r"\| \[(T|NEW)", line) else None


FILES = ("DISCOVERY_REVIEWS.md", "LOG.md", "SOURCES.md", "experiments/README.md", "theories/failed/README.md", "theories/current/README.md")


def choose(old):
    out = {}
    for name in FILES:
        text = git(".", "show", f"upstream/main:{name}").split("\n")
        hot = [0, len(text) + 1]
        for a, n in re.findall(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", git(".", "diff", "-U0", old, "upstream/main", "--", name), re.M):
            hot += range(int(a), int(a) + max(int(n or 1), 1) + 1)
        hot = sorted(set(hot))
        for k in sorted({kind(name, x) for x in text} - {None}):
            spots = []
            for a, b in zip(hot, hot[1:]):
                if b - a < 13:
                    continue
                inside = [i for i in range(a + 5, b - 5) if kind(name, text[i - 1]) == k and text.count(text[i - 1]) == 1]
                last = -99
                for i in inside:                                                                 # several spots in a long quiet run
                    if i - last >= 12:
                        spots.append((min(i - a, b - i), i))
                        last = i
            best = sorted(i for _, i in sorted(spots, reverse=True)[:len(PRS)])
            print(name, k, "quiet spots", len(spots), "lines", best)
            out[f"{name} {k}"] = {str(n): text[i - 1] for n, i in zip(PRS, best)}
    PLACES.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


def main_end(main):
    n = next(i for i, x in enumerate(reversed(main)) if x)
    return "\n" * n


def number(name, block, headings, where="."):
    if name == "experiments/README.md":
        return headings[block[0]]
    m = re.search(r"T-(\d+)|pull/(\d+)\)", block[0]) if name != "DISCOVERY_REVIEWS.md" else re.search(r"(?:on|in) \[#(\d+)\]", block[0])
    if m is None or "[NEW" in block[0] or block[0].startswith("| NEW"):
        return NEW[git(where, "rev-parse", "--abbrev-ref", "HEAD").strip()]
    return int(next(x for x in m.groups() if x))


def entries(name, ours, known):
    """take our entries out of a file, returns them with the kind of each and what is left"""
    blocks, i = [], 0
    while i < len(ours):
        k = kind(name, ours[i])
        if k and ours[i] not in known:
            j = i + 1
            if k == "section":
                while j < len(ours) and not ours[j].startswith("## "):
                    j += 1
            blocks.append((k, ours[i:j]))
            del ours[i:j]
            if k == "review" and i < len(ours) and ours[i] == "":
                del ours[i]
        else:
            i += 1
    return blocks


def place(where, name, blocks, text):
    places = json.loads(PLACES.read_text())
    heads = json.loads(PLACES.with_name("headings.json").read_text())
    for k, b in blocks:
        n = number(name, b, heads, where)
        at = places[f"{name} {k}"].get(str(n))
        if at is None or text.count(at) != 1:
            raise SystemExit(f"{where}: no place for {name} {k} #{n}")
        i = text.index(at)
        if k == "section":
            while b[-1] == "":
                b.pop()
            text[i:i] = b + [""]
        else:
            text[i + 1:i + 1] = ["", *b] if k == "review" else b


def move(where):
    for name in FILES:
        path = Path(where) / name
        main, ours = git(where, "show", f"upstream/main:{name}").split("\n"), path.read_text().split("\n")
        blocks = entries(name, ours, set(main))
        place(where, name, blocks, ours)
        while ours and ours[-1] == "":
            ours.pop()
        path.write_text("\n".join(ours) + main_end(main))                                          # not even a blank line may differ at the end
        print(f"{Path(where).name} {name}: {len(blocks)} moved")
    lost = [x for x in git(where, "diff", "upstream/main", "--", *FILES).split("\n") if re.match(r"-(?!--)\s*\S", x)]
    lost += [f for f in FILES if any(int(n or 1) for n in re.findall(r"^@@ -\d+(?:,(\d+))? ", git(where, "diff", "-U0", "upstream/main", "--", f), re.M))]
    if lost:
        raise SystemExit(f"{where}: lines of main changed: {lost[:3]}")


def rebuild(where, name, ref="upstream/main"):
    """for a file in conflict: the version of main with our entries at their places. False if we added anything that is not an entry"""
    if name not in FILES:
        return False
    base = set(git(where, "show", f"{git(where, 'merge-base', 'HEAD', ref).strip()}:{name}").split("\n"))
    ours, main = git(where, "show", f"HEAD:{name}").split("\n"), git(where, "show", f"{ref}:{name}").split("\n")
    blocks = [(k, b) for k, b in entries(name, ours, base) if b[0] not in main]
    if any(x.strip() and x not in base and x not in main for x in ours):
        return False
    place(where, name, blocks, main)
    (Path(where) / name).write_text("\n".join(main))
    return True


if __name__ == "__main__":
    if sys.argv[1] == "choose":
        choose(sys.argv[2])
    else:
        for w in sys.argv[2:]:
            move(Path(w).resolve())
