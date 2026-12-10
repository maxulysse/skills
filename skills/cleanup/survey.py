#!/usr/bin/env python3
"""Read-only cleanup survey of ~/workspace: branches vs PR state, tmp- folders, test output, caches."""
import json, os, re, subprocess, sys

W = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/workspace")
PROTECTED = {"TEMPLATE", "dev", "main", "master"}
TEST_DIRS = {".nf-test", ".nextflow", "work", "results"}


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True).stdout.strip()


def ok(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True).returncode == 0


def du(p):
    return sh("du", "-sh", p).split("\t")[0]


def slug(url):
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    return m.group(1) if m else None


def branch_status(repo, b, remotes):
    """MERGED-OK: every commit of b is in the merged PR head or in the base branch."""
    hits = []
    for r, s in remotes.items():
        out = sh("gh", "pr", "list", "-R", s, "--head", b, "--state", "all",
                 "--json", "number,state,headRefOid,baseRefName,url")
        hits += [(r, pr) for pr in json.loads(out or "[]")]
    if any(pr["state"] == "OPEN" for _, pr in hits):
        return "OPEN " + next(pr["url"] for _, pr in hits if pr["state"] == "OPEN")
    merged = [(r, pr) for r, pr in hits if pr["state"] == "MERGED"]
    if not merged:
        return ("CLOSED " + hits[0][1]["url"]) if hits else "NO-PR"
    r, pr = merged[0]
    sh("git", "fetch", "-q", r, f"pull/{pr['number']}/head", pr["baseRefName"], cwd=repo)
    extra = sh("git", "rev-list", b, "--not", pr["headRefOid"], f"{r}/{pr['baseRefName']}", cwd=repo)
    n = len(extra.split()) if extra else 0
    return (f"MERGED-OK " if n == 0 else f"MERGED-EXTRA({n}) ") + pr["url"]


def repos():
    for d in sorted(os.listdir(W)):
        p = os.path.join(W, d)
        if os.path.exists(os.path.join(p, ".git")):
            yield d, p


print("# Branches (protected and open-PR branches omitted)")
for d, p in repos():
    if os.path.isfile(os.path.join(p, ".git")):
        continue  # worktree: its branch is listed from the main repo
    sh("git", "fetch", "--all", "--prune", "--quiet", cwd=p)
    remotes = {}  # one remote per GitHub repo
    for r in sh("git", "remote", cwd=p).split():
        s = slug(sh("git", "remote", "get-url", r, cwd=p))
        if s and s not in remotes.values():
            remotes[r] = s
    cur = sh("git", "branch", "--show-current", cwd=p)
    default = sh("git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD", cwd=p).removeprefix("origin/")
    for line in sh("git", "for-each-ref", "--format=%(refname:short)\t%(upstream:short)%(upstream:track)", "refs/heads", cwd=p).splitlines():
        b, up = (line.split("\t") + [""])[:2]
        if b in PROTECTED or b == default:
            continue
        st = branch_status(p, b, remotes)
        if not st.startswith("OPEN"):
            print(f"{d}\t{b}\t{st}\tup={up}\t{'CURRENT' if b == cur else ''}")

print("\n# tmp- folders")
for d in sorted(os.listdir(W)):
    p = os.path.join(W, d)
    if not d.startswith("tmp-") or not os.path.isdir(p):
        continue
    if not os.path.exists(os.path.join(p, ".git")):
        print(f"{d}\tNOT-GIT\t{du(p)}")
        continue
    kind = "worktree" if os.path.isfile(os.path.join(p, ".git")) else "clone"
    dirty = len(sh("git", "status", "--porcelain", cwd=p).splitlines())
    print(f"{d}\t{kind}\t{sh('git', 'branch', '--show-current', cwd=p)}\tdirty={dirty}")

print("\n# Untracked test output")
for d, p in repos():
    for root, dirs, _ in os.walk(p):
        if root.count(os.sep) - p.count(os.sep) >= 3:
            dirs[:] = []
        for t in [x for x in dirs if x in TEST_DIRS]:
            tp = os.path.join(root, t)
            if not sh("git", "ls-files", "--", tp, cwd=p):
                print(f"{du(tp)}\t{os.path.relpath(tp, W)}")
        dirs[:] = [x for x in dirs if x not in TEST_DIRS | {".git", "node_modules"}]

print("\n# Containers and caches")
print(sh("docker", "system", "df"))
home = os.path.expanduser("~")
for c in [".cache/nf-test", ".cache/singularity", ".apptainer/cache"]:
    if os.path.isdir(os.path.join(home, c)):
        print(f"{du(os.path.join(home, c))}\t~/{c}")
big = sh("sh", "-c", "du -sh ~/.cache/* 2>/dev/null | sort -h | grep -E '^[0-9.,]+G'")
print("~/.cache entries over 1G:\n" + (big or "none"))

running = "\n".join(l for l in sh("pgrep", "-a", "java").splitlines() if re.search("nextflow|nf-test", l))
print("\n# Running nextflow/nf-test\n" + (running or "none"))
