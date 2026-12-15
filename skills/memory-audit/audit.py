#!/usr/bin/env python3
"""Survey Claude Code memories in every project folder (read-only), or back them up.

audit.py [workspace]      print the survey; paths under workspace (default ~/workspace) are checked
audit.py --backup <dir>   copy every memory folder and the global CLAUDE.md to a new <dir>, then compare
"""
import filecmp, json, os, re, shutil, subprocess, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CONFIG = Path(os.environ.get("CLAUDE_CONFIG_DIR", "~/.claude")).expanduser()
DAYS = 30
REF = re.compile(r"github\.com/([\w.-]+/[\w.-]+)/(?:pull|issues)/(\d+)|(?<![\w/.-])([\w.-]+/[\w.-]+)#(\d+)")


def folders(projects):
    return [m for m in sorted(projects.glob("*/memory")) if any(m.glob("*.md"))]


def index_problems(mem):
    """Index lines without a file, files without an index line, and [[links]] to no memory."""
    names = {f.name for f in mem.glob("*.md")} - {"MEMORY.md"}
    index = mem / "MEMORY.md"
    listed = set(re.findall(r"\]\(([^)/]+\.md)\)", index.read_text())) if index.exists() else set()
    out = [f"index line without a file: {n}" for n in sorted(listed - names)]
    out += [f"file not in the index: {n}" for n in sorted(names - listed)]
    for f in sorted(mem.glob("*.md")):
        prose = re.sub(r"`[^`\n]*`", "", f.read_text())  # `[[project]]` in code is not a link
        for link in sorted(set(re.findall(r"\[\[([\w-]+)\]\]", prose))):
            if link + ".md" not in names:
                out.append(f"broken link in {f.name}: {link}")
    return out


def refs(text):
    """Full URLs and owner/repo#n. Bare #n has no repo, so it is not checked."""
    return {(a or c, int(b or d)) for a, b, c, d in REF.findall(text)}


def paths(text, workspace):
    """Paths under the workspace, as written. Globs and <placeholders> are skipped."""
    roots = {str(workspace), str(workspace).replace(str(Path.home()), "~", 1)}
    found = set()
    for root in roots:
        for rest in re.findall(re.escape(root) + r"/([^\s`'\"(),;:]+)", text):
            if not re.search(r"[*<>{}$\[\]]", rest):
                found.add(workspace / rest.rstrip("./"))
    return found


def state(ref):
    repo, n = ref
    r = subprocess.run(["gh", "api", f"repos/{repo}/issues/{n}"], capture_output=True, text=True)
    if r.returncode:
        return "UNKNOWN"
    d = json.loads(r.stdout)
    merged = (d.get("pull_request") or {}).get("merged_at")
    return f"MERGED {merged[:10]}" if merged else d["state"].upper()


def backup(projects, dest):
    """Copy, then compare file by file: a copy that silently missed files must not pass."""
    dest.mkdir(parents=True)  # fails if it exists: never overwrite a backup
    pairs = [(f, dest / "projects" / f.relative_to(projects))
             for m in folders(projects) for f in sorted(m.rglob("*")) if f.is_file()]
    if (CONFIG / "CLAUDE.md").exists():
        pairs.append((CONFIG / "CLAUDE.md", dest / "CLAUDE.md"))
    for src, dst in pairs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    bad = [str(s) for s, d in pairs if not filecmp.cmp(s, d, shallow=False)]
    if bad or not pairs:
        sys.exit("Backup FAILED: " + (", ".join(bad) or "no memory found"))
    print(f"Backed up and compared {len(pairs)} files in {dest}")


def survey(projects, workspace):
    mems, now = folders(projects), time.time()
    files = [f for m in mems for f in m.glob("*.md") if f.name != "MEMORY.md"]
    label = lambda f: f"{f.parent.parent.name}/{f.name}"
    print(f"{len(files)} memories in {len(mems)} folders, {sum(f.stat().st_size for f in files) // 1024} KB")

    print(f"\n# Sessions started per folder, last {DAYS} days (a session loads only its own folder's memories)")
    count = {p.name: sum(now - s.stat().st_mtime < DAYS * 86400 for s in p.glob("*.jsonl"))
             for p in projects.iterdir() if p.is_dir()}
    for name, n in sorted(count.items(), key=lambda x: -x[1]):
        if n:
            print(f"{n}\t{name}")

    print("\n# Index and link problems")
    for m in mems:
        for p in index_problems(m):
            print(f"{m.parent.name}\t{p}")

    print("\n# Same name in several folders")
    same = defaultdict(list)
    for f in files:
        same[f.name].append(f.parent.parent.name)
    for name, where in sorted(same.items()):
        if len(where) > 1:
            print(f"{name}\t{', '.join(where)}")

    print("\n# Largest")
    for f in sorted(files, key=lambda f: -f.stat().st_size)[:10]:
        print(f"{f.stat().st_size / 1024:.1f}K\t{label(f)}")

    print("\n# Not changed for the longest time")
    for f in sorted(files, key=lambda f: f.stat().st_mtime)[:10]:
        print(f"{time.strftime('%Y-%m-%d', time.localtime(f.stat().st_mtime))}\t{label(f)}")

    print("\n# Changed in the last 2 hours (another session may be using them)")
    for f in files:
        if now - f.stat().st_mtime < 7200:
            print(label(f))

    print("\n# Missing paths")
    for f in files:
        for p in sorted(paths(f.read_text(), workspace)):
            if not p.exists():
                print(f"{label(f)}\t{p}")

    print("\n# PRs and issues (live state)")
    used = defaultdict(list)
    for f in files:
        for r in refs(f.read_text()):
            used[r].append(label(f))
    with ThreadPoolExecutor(8) as pool:
        for (repo, n), st in zip(sorted(used), pool.map(state, sorted(used))):
            print(f"{st}\thttps://github.com/{repo}/issues/{n}\t{', '.join(sorted(used[repo, n]))}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--backup"]:
        if len(a) != 2:
            sys.exit(__doc__)
        backup(CONFIG / "projects", Path(a[1]).expanduser())
    else:
        survey(CONFIG / "projects", Path(a[0] if a else "~/workspace").expanduser())
