"""Post office between the research agent (cloud) and GitHub discussions of the project. Runs on @abarsegov's computer.

    python3 -I post_office.py --dry      show what would be done
    python3 -I post_office.py            do it

Run inside any clone of abarsegov/whales2human with a signed-in `gh`. No checkout is changed.
Out: opens the pull requests marked "to open" and posts the texts of journal/comments/ that are not out yet.
In:  saves the discussion of every pull request we take part in to branch claude/inbox, one JSON file each. Also issue #1062, which
     AGENTS.md asks us to read before we choose a question, and the titles of all open pull requests, so that we do not repeat work.
GitHub is asked only about what has changed since the last complete run, and about everything once a day. `--all` asks about everything now.
It never merges, never deletes and pushes to claude/inbox only."""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

UP, FORK, OWNER = "DenisSergeevitch/whales2human", "abarsegov/whales2human", "abarsegov"
JOURNAL, INBOX = "claude/awesome-bardeen-nn9g78", "claude/inbox"
MARK = re.compile(r"\A<!-- w2h-queue: (\S+)(?: reply-to=(\d+))? -->")
WATCH = 1062                # data requests and ongoing research
MOST = 5                    # comments per run
DRY = "--dry" in sys.argv
CHANGED = None              # number: issue or pull request changed since the last complete run. None: ask about everything


def run(*a, text=None, env=None, check=True):
    r = subprocess.run(a, input=text, capture_output=True, text=True, encoding="utf-8", env=env)
    if check and r.returncode:
        raise SystemExit(f"{' '.join(a[:4])} failed\n{r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else None


def read(path):
    """one answer of GitHub, asked up to four times when it is slow or fails"""
    for wait in (5, 20, 60, None):
        try:
            r = subprocess.run(("gh", "api", path), capture_output=True, text=True, encoding="utf-8", timeout=120)
            if r.returncode == 0:
                return json.loads(r.stdout)
            why = r.stderr.strip()
        except subprocess.TimeoutExpired:
            why = "no answer in two minutes"
        if wait is None or "HTTP 404" in why:
            raise SystemExit(f"gh api {path} failed\n{why}")
        time.sleep(wait)


def get(path):
    out = []
    for page in range(1, 30):
        part = read(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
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
        number = re.match(r"\| \[#(\d+)\]", row)
        old = kept(int(number.group(1))) if number else None
        if old and (old["state"] != "open" or (old["title"], old["body"]) == (title.group(1), body)):
            ours.append(old["number"])
            continue
        found = get(f"repos/{UP}/pulls?head={OWNER}:{branch}&state=all")
        if found:
            ours.append(found[0]["number"])
            old = found[0]["title"], (found[0]["body"] or "").replace("\r\n", "\n").strip()
            if found[0]["state"] == "open" and old != (title.group(1), body):
                print(f"update title and text of #{found[0]['number']}")
                if not DRY:
                    send("PATCH", f"repos/{UP}/pulls/{found[0]['number']}", title=title.group(1), body=body)
                    discussion(found[0]["number"], fresh=True)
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


def stored(name):
    """a file of the inbox branch as it is on GitHub"""
    text = run("git", "show", f"origin/{INBOX}:inbox/{name}.json", check=False)
    return json.loads(text) if text else None


def kept(n):
    """the stored discussion, if nothing has changed there since"""
    old = stored(n) if CHANGED is not None and n not in CHANGED else None
    return old if old and "body" in old else None


def board():
    """what others work on and ask for"""
    issue, pulls = stored(f"issue-{WATCH}"), stored("open-pulls")
    if CHANGED is not None and issue and pulls:
        if WATCH in CHANGED:
            issue = asked()
        now = {p["number"]: p for p in pulls}
        for n, x in CHANGED.items():
            if "pull_request" in x:
                old = now.pop(n, {})
                if x["state"] == "open":
                    now[n] = dict(number=n, title=x["title"], author=x["user"]["login"], draft=x.get("draft"), updated_at=x.get("updated_at"), branch=old.get("branch"))
        return {f"issue-{WATCH}": issue, "open-pulls": [now[n] for n in sorted(now, reverse=True)]}
    pulls = [dict(number=p["number"], title=p["title"], author=p["user"]["login"], draft=p.get("draft"), updated_at=p.get("updated_at"),
                  branch=p["head"]["ref"]) for p in get(f"repos/{UP}/pulls?state=open")]
    return {f"issue-{WATCH}": asked(), "open-pulls": pulls}


def asked():
    issue = read(f"repos/{UP}/issues/{WATCH}")
    return dict(short([issue])[0], title=issue["title"], comments=short(get(f"repos/{UP}/issues/{WATCH}/comments")))


FRESH = {}


def discussion(n, fresh=False):
    old = None if fresh or n in FRESH else kept(n)
    if old:
        return old
    if fresh or n not in FRESH:
        p = read(f"repos/{UP}/pulls/{n}")
        FRESH[n] = dict(number=n, title=p["title"], author=p["user"]["login"], state="merged" if p["merged_at"] else p["state"],
                        head=p["head"]["sha"], body=(p.get("body") or "").replace("\r\n", "\n").strip(),
                        comments=short(get(f"repos/{UP}/issues/{n}/comments")), reviews=short(get(f"repos/{UP}/pulls/{n}/reviews")),
                        line_comments=short(get(f"repos/{UP}/pulls/{n}/comments")))
    return FRESH[n]


def post(talks):
    sent = 0
    for name in names("journal/comments"):
        n = re.match(r"(\d+)", name.split("/")[-1])
        text = show(name)
        m = MARK.match(text)
        if not n or not m:
            continue
        n = int(n.group(1))
        if n not in talks:
            talks[n] = discussion(n)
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
            talks[n] = discussion(n, fresh=True)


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


def changed(start):
    """what has changed since the last complete run in this clone, and when everything was asked for last"""
    try:
        last = json.load(open(run("git", "rev-parse", "--git-path", "w2h-last-pass").strip()))
    except (OSError, ValueError):
        return None, start.isoformat()
    if "--all" in sys.argv or start - datetime.fromisoformat(last["all"]) > timedelta(hours=24):
        return None, start.isoformat()
    since = (datetime.fromisoformat(last["run"]) - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {x["number"]: x for x in get(f"repos/{UP}/issues?state=all&since={since}")}, last["all"]


def main():
    global CHANGED
    if FORK.lower() not in run("git", "remote", "get-url", "origin").lower():
        raise SystemExit(f"run this inside a clone of {FORK}")
    run("git", "fetch", "-q", "origin", f"+refs/heads/{JOURNAL}:refs/remotes/origin/{JOURNAL}")
    run("git", "fetch", "-q", "origin", f"+refs/heads/{INBOX}:refs/remotes/origin/{INBOX}", check=False)
    start = datetime.now(timezone.utc)
    CHANGED, everything = changed(start)
    print("asking about everything, this takes a while" if CHANGED is None else f"{len(CHANGED)} issues and pull requests changed since the last run")
    talks = {n: discussion(n) for n in pull_requests()}
    post(talks)
    save(talks, board())
    if not DRY:
        with open(run("git", "rev-parse", "--git-path", "w2h-last-pass").strip(), "w") as f:
            json.dump(dict(run=start.isoformat(), all=everything), f)


if __name__ == "__main__":
    main()
