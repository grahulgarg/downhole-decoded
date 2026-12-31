#!/usr/bin/env python3
"""The owner's button: shows each waiting reel, asks for approval, then sends the approved ones to GitHub, which posts them.
Double-click approve.cmd. Nothing is sent unless a person types the reel's number."""
import csv, os, re, shutil, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import ig

ROOT = Path(__file__).resolve().parent
IST = timezone(timedelta(hours=5, minutes=30))
KEEP_DAYS = 3         # posted videos stay in media/ this long, then move to studio/archive (not on GitHub)


def git(*a, **k):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", **k)


def free_slot(taken, now):
    """The next 19:00 (India) that is at least 45 minutes away and has no reel yet."""
    days = {t.astimezone(IST).date() for t in taken}
    t = now.astimezone(IST).replace(hour=19, minute=0, second=0, microsecond=0)
    while t < now + timedelta(minutes=45) or t.date() in days:
        t += timedelta(days=1)
    return t


def move(id_, when):
    f = ig.ROOT / "calendar.csv"
    with open(f, encoding="utf-8-sig", newline="") as h: rows = list(csv.reader(h))
    for r in rows[1:]:
        if r[0] == id_: r[1] = when.isoformat(timespec="minutes")
    with open(f, "w", encoding="utf-8", newline="") as h: csv.writer(h, lineterminator="\n").writerows(rows)


def waiting(now):
    a, p = ig.read_json("approvals.json"), ig.read_json("published.json")
    return [r for r in ig.rows() if ig.state_of(r, a, p, now) in
            ("needs your approval", "changed since approval", "missed (pick a new time)")]


def tidy(now):
    """Old posted videos leave media/, so the public site stays small. Nothing is deleted."""
    done, moved = ig.read_json("published.json"), []
    for r in ig.rows():
        at = done.get(r["id"], {}).get("posted_at")
        v = ig.ROOT / r["video"] if r["video"] else None
        if at and v and v.is_file() and now - datetime.fromisoformat(at) > timedelta(days=KEEP_DAYS):
            to = ig.ROOT / "studio/archive"; to.mkdir(parents=True, exist_ok=True)
            shutil.move(v, to / v.name); moved.append(r["video"])
    return moved


def private_text(diff, words):
    """Keys or private words that must never reach the public repository."""
    found = [w for w in words if w.strip() and w.strip().lower() in diff.lower()]
    if re.search(r"\b(EAA|IGAA)[A-Za-z0-9]{30,}", diff): found.append("something that looks like an Instagram key")
    return found


def send(ids):
    paths = ["calendar.csv", "state/approvals.json", "studio/topics.csv", "studio/lessons.md", "studio/engine", "media", "captions",
             ".claude/skills", ".gitignore", "CLAUDE.md", "README.md", "approve.cmd", "approve.py", "ig.py", "tests"]
    paths += [str(f.relative_to(ROOT)) for i in ids for f in (ROOT / "studio/reels").glob(f"{i}-*")]
    paths = [p for p in paths if (ROOT / p).exists()]
    g = git("add", "-A", "--", *paths)
    if g.returncode: raise ig.Stop("Git could not collect the files: " + g.stderr.strip())
    w = ROOT / ".git/info/private-words"
    bad = private_text(git("diff", "--cached", "--no-color").stdout, w.read_text(encoding="utf-8").splitlines() if w.exists() else [])
    if bad:
        git("reset", "-q")
        raise ig.Stop("Not sent. The files contain private text: " + ", ".join(bad))
    for step in (["commit", "-m", "Approve reel " + ", ".join(ids)], ["pull", "--rebase", "--autostash"], ["push"]):
        g = git(*step)
        if g.returncode:
            raise ig.Stop(f"Git stopped at '{step[0]}': {(g.stderr or g.stdout).strip()}\nTell Claude; the approval itself is saved.")


def main():
    ig.load_env()
    now = datetime.now(timezone.utc)
    list_ = waiting(now)
    if not list_: print("No reel is waiting for you."); return
    ok = []
    for r in list_:
        if r["when"] < now + timedelta(minutes=45):
            new = free_slot([x["when"] for x in ig.rows() if x["id"] != r["id"] and ig.ready(x)], now)
            move(r["id"], new); print(f"{r['id']}: its time has passed, so it moves to {new:%A %d %B at %H:%M}.")
        os.startfile(ROOT / r["video"])
        before = ig.read_json("approvals.json").get(r["id"])
        ig.cmd_approve(r["id"])
        if ig.read_json("approvals.json").get(r["id"]) != before: ok.append(r["id"])
    if ok:
        tidy(now); print("Sending to GitHub..."); send(ok)
        print("Done. GitHub posts " + ", ".join(ok) + " at the time shown. Your laptop can be off.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    try: main()
    except ig.Stop as e: print(f"Stopped: {e}"); sys.exit(1)
