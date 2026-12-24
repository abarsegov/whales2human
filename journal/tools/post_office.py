"""Post office between the research agent (cloud) and GitHub discussions of the project. Runs on @abarsegov's computer.

    python3 -I post_office.py --dry      show what would be done
    python3 -I post_office.py            do it

Run inside any clone of abarsegov/whales2human with a signed-in `gh`. No checkout is changed.
Out: opens the pull requests marked "to open" and posts the texts of journal/comments/ that are not out yet.
In:  saves the discussion of every pull request we take part in to branch claude/inbox, one JSON file each. Also issue #1062, which
     AGENTS.md asks us to read before we choose a question, and the titles of all open pull requests, so that we do not repeat work.
It never merges, never deletes and pushes to claude/inbox only."""
import json
import os
import re
import subprocess
import sys
import tempfile

UP, FORK, OWNER = "DenisSergeevitch/whales2human", "abarsegov/whales2human", "abarsegov"
JOURNAL, INBOX = "claude/awesome-bardeen-nn9g78", "claude/inbox"
MARK = re.compile(r"\A<!-- w2h-queue: (\S+)(?: reply-to=(\d+))? -->")
WATCH = 1062                # data requests and ongoing research
MOST = 5                    # comments per run
DRY = "--dry" in sys.argv


def run(*a, text=None, env=None, check=True):
    r = subprocess.run(a, input=text, capture_output=True, text=True, encoding="utf-8", env=env)
    if check and r.returncode:
        raise SystemExit(f"{' '.join(a[:4])} failed\n{r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else None


def get(path):
    out = []
    for page in range(1, 30):
        part = json.loads(run("gh", "api", f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}"))
        out += part
        if len(part) < 100:
            break
    return out


def send(method, path, **body):
    return json.loads(run("gh", "api", "-X", method, path, "--input", "-", text=json.dumps(body)))


def show(name):
    return run("git", "show", f"origin/{JOURNAL}:{name}")


def names(folder):
    return run("git", "ls-tree", "--name-only", f"origin/{JOURNAL}", f"{folder}/").split()


def pull_requests():
    """Open what is marked "to open". Returns the numbers of all our pull requests."""
    ours = []
    for row in show("journal/open-pull-requests.md").splitlines():
        m = re.search(r"\| `(claude/[^`]+)` \| \[[^\]]+\]\((pull-requests/[\w.-]+\.md)\) \|", row)
        if not m:
            continue
        branch, text = m.group(1), show("journal/" + m.group(2))
        title = re.match(r"<!--\s*Title:\s*(.*?)\s*-->\s*", text, re.S)
        body = text[title.end():].strip()
        found = get(f"repos/{UP}/pulls?head={OWNER}:{branch}&state=all")
        if found:
            ours.append(found[0]["number"])
            old = found[0]["title"], (found[0]["body"] or "").replace("\r\n", "\n").strip()
            if found[0]["state"] == "open" and old != (title.group(1), body):
                print(f"update title and text of #{found[0]['number']}")
                if not DRY:
                    send("PATCH", f"repos/{UP}/pulls/{found[0]['number']}", title=title.group(1), body=body)
        elif row.startswith("| to open"):
            print(f"open {branch}: {title.group(1)}")
            if not DRY:
                new = send("POST", f"repos/{UP}/pulls", title=title.group(1), head=f"{OWNER}:{branch}", base="main", body=body)
                ours.append(new["number"])
                print("  ", new["html_url"])
    return ours


def short(items):
    keep = ("id", "created_at", "updated_at", "submitted_at", "body", "state", "path", "line", "in_reply_to_id", "html_url", "author_association")
    return [dict({k: x[k] for k in keep if x.get(k) is not None}, user=(x.get("user") or {}).get("login")) for x in items]


def board():
    """what others work on and ask for"""
    issue = json.loads(run("gh", "api", f"repos/{UP}/issues/{WATCH}"))
    pulls = [dict(number=p["number"], title=p["title"], author=p["user"]["login"], draft=p.get("draft"), updated_at=p.get("updated_at"),
                  branch=p["head"]["ref"]) for p in get(f"repos/{UP}/pulls?state=open")]
    return {f"issue-{WATCH}": dict(short([issue])[0], title=issue["title"], comments=short(get(f"repos/{UP}/issues/{WATCH}/comments"))),
            "open-pulls": pulls}


def discussion(n):
    p = json.loads(run("gh", "api", f"repos/{UP}/pulls/{n}"))
    return dict(number=n, title=p["title"], author=p["user"]["login"], state="merged" if p["merged_at"] else p["state"],
                head=p["head"]["sha"],
                comments=short(get(f"repos/{UP}/issues/{n}/comments")), reviews=short(get(f"repos/{UP}/pulls/{n}/reviews")),
                line_comments=short(get(f"repos/{UP}/pulls/{n}/comments")))


def post(talks):
    sent = 0
    for name in names("journal/comments"):
        n = re.match(r"(\d+)", name.split("/")[-1])
        text = show(name)
        m = MARK.match(text)
        if not n or not m:
            continue
        n = int(n.group(1))
        talks.setdefault(n, discussion(n))
        out = [x for k in ("comments", "line_comments") for x in talks[n][k] if (x["body"] or "").startswith(f"<!-- w2h-queue: {m.group(1)}")]
        if out:
            continue
        if sent == MOST:
            print("more texts wait for the next run")
            break
        sent += 1
        # GitHub threads replies under line comments only. A reply to anything else goes out as an ordinary comment.
        line = m.group(2) if m.group(2) in {str(x["id"]) for x in talks[n]["line_comments"]} else None
        print(f"comment on #{n}: {m.group(1)}" + (f" in reply to {line}" if line else ""))
        if not DRY:
            where = f"pulls/{n}/comments/{line}/replies" if line else f"issues/{n}/comments"
            print("  ", send("POST", f"repos/{UP}/{where}", body=text.strip())["html_url"])
            talks[n] = discussion(n)


def save(talks, more):
    """Commit the discussions to the inbox branch without touching the working copy."""
    old = run("git", "rev-parse", "-q", "--verify", f"refs/remotes/origin/{INBOX}", check=False)
    old = old.strip() if old else None
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"))
        if old:
            run("git", "read-tree", old, env=env)
        for n, t in [*sorted(talks.items()), *more.items()]:
            blob = run("git", "hash-object", "-w", "--stdin", text=json.dumps(t, indent=1, ensure_ascii=False) + "\n").strip()
            run("git", "update-index", "--add", "--cacheinfo", f"100644,{blob},inbox/{n}.json", env=env)
        tree = run("git", "write-tree", env=env).strip()
    if old and run("git", "rev-parse", f"{old}^{{tree}}").strip() == tree:
        return print("inbox: nothing new")
    commit = run("git", "commit-tree", tree, *(("-p", old) if old else ()), "-m", "Inbox: discussions of our pull requests").strip()
    print(f"inbox: {len(talks)} discussions saved" + (" (dry run, not pushed)" if DRY else ""))
    if not DRY:
        run("git", "push", "-q", "origin", f"{commit}:refs/heads/{INBOX}")


def main():
    if FORK.lower() not in run("git", "remote", "get-url", "origin").lower():
        raise SystemExit(f"run this inside a clone of {FORK}")
    run("git", "fetch", "-q", "origin", f"+refs/heads/{JOURNAL}:refs/remotes/origin/{JOURNAL}")
    run("git", "fetch", "-q", "origin", f"+refs/heads/{INBOX}:refs/remotes/origin/{INBOX}", check=False)
    talks = {n: discussion(n) for n in pull_requests()}
    post(talks)
    save(talks, board())


if __name__ == "__main__":
    main()
