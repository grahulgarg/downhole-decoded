#!/usr/bin/env python3
"""Post reels to Instagram from calendar.csv with Meta's official API.

  python ig.py check            is the key working, and is it the right account?
  python ig.py list             the calendar and what state each reel is in
  python ig.py approve 001      review one reel and approve it (a person does this)
  python ig.py publish-due      post approved reels whose time has come
  python ig.py stats            views, reach, likes, saves and shares per reel
  python ig.py refresh          get a new 60-day key

Python 3.11+, no packages to install.
"""
import csv, hashlib, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LATE_LIMIT = timedelta(hours=24)      # older than this is reported, not posted
POLL_SECONDS, POLL_TRIES = 30, 20


class Stop(Exception):
    """A problem to show the person in plain words."""


def load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def token():
    t = os.environ.get("IG_ACCESS_TOKEN", "")
    if not t:
        raise Stop("IG_ACCESS_TOKEN is empty. Put it in .env, or in the repository's Actions secrets.")
    return t


def api(method, path, versioned=True, **params):
    base = os.environ.get("IG_API_BASE", "https://graph.instagram.com")
    url = f"{base}/{'v26.0/' if versioned else ''}{path}"
    data = urllib.parse.urlencode({**params, "access_token": token()})
    req = (urllib.request.Request(url, data=data.encode(), method="POST") if method == "POST"
           else urllib.request.Request(f"{url}?{data}"))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace").replace(token(), "[key hidden]")
        try:
            body = json.loads(body)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            body = body[:300]
        raise Stop(f"Instagram refused {path.split('/')[-1]} (HTTP {e.code}): {body}") from None
    except urllib.error.URLError as e:
        raise Stop(f"Could not reach Instagram: {e.reason}") from None


def read_json(name):
    f = ROOT / "state" / name
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def write_json(name, data):
    f = ROOT / "state" / name
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def rows():
    with open(ROOT / "calendar.csv", encoding="utf-8-sig", newline="") as f:
        out = list(csv.DictReader(f))
    seen = set()
    for r in out:
        if r["id"] in seen:
            raise Stop(f"calendar.csv has the id {r['id']} twice.")
        seen.add(r["id"])
        try:
            r["when"] = datetime.fromisoformat(r["publish_at"])
        except ValueError:
            raise Stop(f"{r['id']}: publish_at should look like 2027-01-03T19:00+05:30.") from None
        if r["when"].tzinfo is None:
            raise Stop(f"{r['id']}: add the time zone to publish_at, such as +05:30.")
    return out


def ready(r):
    return bool(r["video"] and r["caption"])


def caption(r):
    return (ROOT / r["caption"]).read_text(encoding="utf-8").strip()


def problems(r):
    """Instagram's published limits for reels, checked before anything is sent."""
    out = []
    for key in ("video", "caption", "cover"):
        if r[key] and not (ROOT / r[key]).is_file():
            out.append(f"{r[key]} is missing")
    if out:
        return out
    text = caption(r)
    if len(text) > 2200: out.append("the caption is over 2,200 characters")
    if len(re.findall(r"#\w+", text)) > 30: out.append("the caption has more than 30 hashtags")
    if (ROOT / r["video"]).stat().st_size > 300_000_000: out.append("the video is over 300 MB")
    if r["cover"]:
        c = ROOT / r["cover"]
        if c.read_bytes()[:3] != b"\xff\xd8\xff": out.append("the cover is not a JPEG")
        if c.stat().st_size > 8_000_000: out.append("the cover is over 8 MB")
    return out


def fingerprint(r):
    """Changes if the video, cover, caption or time changes, so an old approval stops counting."""
    h = hashlib.sha256(r["when"].astimezone(timezone.utc).isoformat().encode())
    for key in ("video", "cover"):
        h.update(b"|" + ((ROOT / r[key]).read_bytes() if r[key] else b""))
    h.update(b"|" + caption(r).encode())      # text, so Windows line endings don't matter
    return h.hexdigest()


def state_of(r, approvals, published, now):
    if r["id"] in published: return "posted"
    if not ready(r): return "idea"
    if problems(r): return "has a problem"
    a = approvals.get(r["id"])
    if not a: return "needs your approval"
    if a["fingerprint"] != fingerprint(r): return "changed since approval"
    if now - r["when"] > LATE_LIMIT: return "missed (pick a new time)"
    return "due now" if now >= r["when"] else "scheduled"


def me():
    d = api("GET", "me", fields="user_id,username")
    d = d["data"][0] if isinstance(d.get("data"), list) else d
    want = os.environ.get("IG_USERNAME", "")
    if want and d["username"] != want:
        raise Stop(f"This key belongs to @{d['username']}, not @{want}. Nothing was done.")
    return d


def cmd_check():
    d = me()
    print(f"Connected to @{d['username']}.")
    for r in rows():
        if ready(r):
            p = problems(r)
            print(f"  {r['id']}: {'; '.join(p) if p else 'files are fine'}")
    first = next((r for r in rows() if ready(r)), None)
    if first:
        print(f"  Media address: {media_url(first['video'])} works")


def media_url(path):
    base = os.environ.get("MEDIA_BASE_URL", "").rstrip("/")
    if not base or "YOUR-GITHUB-NAME" in base:
        raise Stop("Set MEDIA_BASE_URL to the public address of this folder.")
    url = f"{base}/{urllib.parse.quote(path)}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            size = int(r.headers.get("Content-Length") or 0)
    except (urllib.error.URLError, ValueError) as e:
        raise Stop(f"{url} can't be downloaded ({e}). Instagram needs a public address.") from None
    if size and size != (ROOT / path).stat().st_size:
        raise Stop(f"{url} is a different version from the file here. Wait for the site to update.")
    return url


def cmd_list():
    now, a, p = datetime.now(timezone.utc), read_json("approvals.json"), read_json("published.json")
    for r in rows():
        s = state_of(r, a, p, now)
        more = p[r["id"]].get("link", "") if s == "posted" else "; ".join(problems(r)) if s == "has a problem" else ""
        print(f"{r['id']}  {r['when']:%a %d %b %Y %H:%M}  {s:<26} {r['title']}  {more}")


def cmd_approve(id_):
    r = next((r for r in rows() if r["id"] == id_), None)
    if not r: raise Stop(f"There is no reel {id_} in calendar.csv.")
    if id_ in read_json("published.json"): raise Stop(f"{id_} is already posted.")
    if not ready(r): raise Stop(f"{id_} is still an idea: it has no video or caption yet.")
    if problems(r): raise Stop(f"{id_}: {'; '.join(problems(r))}.")
    if r["when"] <= datetime.now(timezone.utc): raise Stop(f"{id_}: that time has passed. Pick a later one.")
    if not sys.stdin.isatty(): raise Stop("Approval needs a person at the keyboard. Run this in your own terminal.")
    print(f"\n{r['title']}\nPosts:  {r['when']:%A %d %B %Y at %H:%M (UTC%z)}\nTo:     @{os.environ.get('IG_USERNAME', '?')}"
          f"\nVideo:  {ROOT / r['video']}\nCover:  {ROOT / r['cover'] if r['cover'] else 'a frame Instagram picks'}\n\n{caption(r)}\n")
    if input(f"Watched it with sound? Type {id_} to approve: ").strip() != id_:
        print("Not approved."); return
    a = read_json("approvals.json")
    a[id_] = {"fingerprint": fingerprint(r), "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    write_json("approvals.json", a)
    print("Approved. Commit and push so the scheduler sees it.")


def already_live(user, r):
    """Guards against a second copy if an earlier run posted but could not save its note."""
    for m in api("GET", f"{user}/media", fields="id,caption,permalink,timestamp", limit=25).get("data", []):
        if (m.get("caption") or "").strip() == caption(r):
            return m
    return None


def publish(user, r):
    live = already_live(user, r)
    if live:
        return {"media_id": live["id"], "link": live.get("permalink", ""), "note": "was already live"}
    args = {"media_type": "REELS", "video_url": media_url(r["video"]), "caption": caption(r), "share_to_feed": "true"}
    if r["cover"]: args["cover_url"] = media_url(r["cover"])
    box = api("POST", f"{user}/media", **args)["id"]
    for _ in range(POLL_TRIES):
        code = api("GET", box, fields="status_code")["status_code"]
        if code == "FINISHED": break
        if code in ("ERROR", "EXPIRED"): raise Stop(f"{r['id']}: Instagram could not process the video ({code}).")
        time.sleep(POLL_SECONDS)
    else:
        raise Stop(f"{r['id']}: Instagram is still processing. The next run will try again.")
    media = api("POST", f"{user}/media_publish", creation_id=box)["id"]
    out = {"media_id": media, "link": ""}
    try:
        out["link"] = api("GET", media, fields="permalink").get("permalink", "")
    except Stop as e:
        print(f"{r['id']}: posted, but its link could not be read. {e}")
    return out


def cmd_publish_due():
    now, a, done, failed = datetime.now(timezone.utc), read_json("approvals.json"), read_json("published.json"), False
    due = [r for r in rows() if state_of(r, a, done, now) == "due now"]
    for r in rows():
        s = state_of(r, a, done, now)
        if s not in ("idea", "posted", "scheduled", "due now") and now >= r["when"]:
            print(f"{r['id']}: not posted, {s}.")
    if not due:
        print("Nothing is due."); return
    user = me()["user_id"]
    for r in due:
        try:
            done[r["id"]] = {**publish(user, r), "posted_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            write_json("published.json", done)
            print(f"{r['id']}: posted. {done[r['id']]['link']}")
        except Stop as e:
            failed = True; print(f"{r['id']}: not posted. {e}")
    if failed: sys.exit(1)


def cmd_stats():
    me()
    for id_, p in read_json("published.json").items():
        d = api("GET", f"{p['media_id']}/insights", metric="views,reach,likes,comments,saved,shares")["data"]
        print(id_, "  ".join(f"{m['name']} {m['values'][0]['value']}" for m in d), p.get("link", ""))


def cmd_refresh():
    """Writes the new key to .env, or to a file named in NEW_TOKEN_FILE. Never prints it."""
    d = api("GET", "refresh_access_token", versioned=False, grant_type="ig_refresh_token")
    days, target = d["expires_in"] // 86400, os.environ.get("NEW_TOKEN_FILE")
    if target:
        Path(target).write_text(d["access_token"], encoding="utf-8")
    else:
        f = ROOT / ".env"
        if not f.exists(): raise Stop("There is no .env to save the new key in.")
        text = re.sub(r"(?m)^IG_ACCESS_TOKEN=.*$", lambda _: "IG_ACCESS_TOKEN=" + d["access_token"], f.read_text(encoding="utf-8"))
        f.write_text(text, encoding="utf-8")
    print(f"New key saved. It lasts {days} days.")


def main(argv):
    load_env()
    cmds = {"check": cmd_check, "list": cmd_list, "publish-due": cmd_publish_due, "stats": cmd_stats, "refresh": cmd_refresh}
    if len(argv) == 2 and argv[0] == "approve": cmd_approve(argv[1])
    elif len(argv) == 1 and argv[0] in cmds: cmds[argv[0]]()
    else: print(__doc__); return 2
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Stop as e:
        print(f"Stopped: {e}"); sys.exit(1)
