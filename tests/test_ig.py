"""Runs the whole flow against a pretend Instagram on this computer. Posts nothing."""
import csv, json, os, sys, tempfile, threading, unittest, urllib.parse
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ig

KEY = "TESTKEY123"

class Fake(BaseHTTPRequestHandler):
    log, live, status, accounts = [], [], ["IN_PROGRESS", "FINISHED"], [("77", "downhole_decoded")]
    def log_message(self, *a): pass
    def send(self, d, code=200):
        b = json.dumps(d).encode(); self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_HEAD(self):
        f = ig.ROOT / urllib.parse.unquote(self.path.removeprefix("/files/"))
        self.send_response(200 if f.is_file() else 404)
        if f.is_file(): self.send_header("Content-Length", str(f.stat().st_size))
        self.end_headers()
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); C = type(self)
        if q.get("access_token") != KEY: return self.send({"error": {"message": f"bad key {q.get('access_token')}"}}, 400)
        p = u.path.removeprefix("/v27.0")
        if p == "/me/assigned_instagram_accounts": return self.send({"data": [{"id": n, "username": u} for n, u in C.accounts]})
        if p == "/77/media": return self.send({"data": C.live})
        if p == "/box1": return self.send({"status_code": C.status.pop(0) if len(C.status) > 1 else C.status[0]})
        if p == "/media1": return self.send({"permalink": "https://www.instagram.com/reel/x/"})
        self.send({"error": {"message": "unknown " + p}}, 404)
    def do_POST(self):
        q = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers["Content-Length"])).decode())); C = type(self); C.log.append((self.path, q))
        if self.path.endswith("/media"): return self.send({"id": "box1"})
        if self.path.endswith("/media_publish"):
            C.live.append({"id": "media1", "caption": C.log[-2][1]["caption"], "permalink": "https://www.instagram.com/reel/x/"}); return self.send({"id": "media1"})

class Flow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); ig.ROOT = Path(self.tmp.name); ig.POLL_SECONDS = 0
        Fake.log, Fake.live, Fake.status, Fake.accounts = [], [], ["IN_PROGRESS", "FINISHED"], [("77", "downhole_decoded")]
        self.srv = HTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{self.srv.server_port}"
        self.env = mock.patch.dict(os.environ, {"IG_API_BASE": base, "MEDIA_BASE_URL": base + "/files", "IG_ACCESS_TOKEN": KEY, "IG_USERNAME": "downhole_decoded"}); self.env.start()
        (ig.ROOT / "v.mp4").write_bytes(b"video"); (ig.ROOT / "c.jpg").write_bytes(b"\xff\xd8\xff cover"); (ig.ROOT / "t.txt").write_text("Hello 🎯 #oil", encoding="utf-8")
        self.calendar(minutes=-5)
    def tearDown(self): self.env.stop(); self.srv.shutdown(); self.srv.server_close(); self.tmp.cleanup()
    def calendar(self, minutes):
        self.when = (datetime.now(timezone.utc) + timedelta(minutes=minutes)).isoformat(timespec="seconds")
        with open(ig.ROOT / "calendar.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow("id publish_at title video cover caption".split()); w.writerow(["001", self.when, "T", "v.mp4", "c.jpg", "t.txt"]); w.writerow(["002", self.when, "IDEA", "", "", ""])
    def approve(self): ig.write_json("approvals.json", {"001": {"fingerprint": ig.fingerprint(ig.rows()[0])}})
    def posted(self): return [p for p, _ in Fake.log if p.endswith("media_publish")]

    def test_posts_once_with_cover_and_caption(self):
        self.approve(); ig.cmd_publish_due(); ig.cmd_publish_due()
        self.assertEqual(len(self.posted()), 1); q = Fake.log[0][1]
        self.assertEqual((q["media_type"], q["caption"]), ("REELS", "Hello 🎯 #oil")); self.assertTrue(q["cover_url"].endswith("/files/c.jpg"))
        self.assertIn("reel/x", ig.read_json("published.json")["001"]["link"])
    def test_unapproved_is_not_posted(self): ig.cmd_publish_due(); self.assertEqual(Fake.log, [])
    def test_change_after_approval_blocks(self):
        self.approve(); (ig.ROOT / "t.txt").write_text("Different", encoding="utf-8"); ig.cmd_publish_due(); self.assertEqual(Fake.log, [])
    def test_future_waits_and_old_is_skipped(self):
        for m in (60, -60 * 30): self.calendar(m); self.approve(); ig.cmd_publish_due()
        self.assertEqual(Fake.log, [])
    def test_lost_note_does_not_post_twice(self):
        self.approve(); ig.cmd_publish_due(); ig.write_json("published.json", {}); ig.cmd_publish_due(); self.assertEqual(len(self.posted()), 1)
    def test_wrong_account_stops(self):
        self.approve()
        for accounts in ([("88", "some_other_account")], []):
            Fake.accounts = accounts
            with self.assertRaises(ig.Stop): ig.cmd_publish_due()
        self.assertEqual(Fake.log, [])
    def test_picks_the_right_account_of_several(self):
        self.approve(); Fake.accounts = [("88", "some_other_account"), ("77", "downhole_decoded")]; ig.cmd_publish_due()
        self.assertEqual([p for p, _ in Fake.log], ["/v27.0/77/media", "/v27.0/77/media_publish"])
    def test_no_username_stops(self):
        self.approve(); os.environ["IG_USERNAME"] = ""
        with self.assertRaises(ig.Stop): ig.cmd_publish_due()
        self.assertEqual(Fake.log, [])
    def test_processing_error_is_not_published(self):
        self.approve(); Fake.status = ["ERROR"]
        with self.assertRaises(SystemExit): ig.cmd_publish_due()
        self.assertEqual(self.posted(), [])
    def test_key_never_shown_in_errors(self):
        os.environ["IG_ACCESS_TOKEN"] = "WRONGKEY"
        with self.assertRaises(ig.Stop) as e: ig.me()
        self.assertNotIn("WRONGKEY", str(e.exception))
    def test_approval_needs_a_person(self):
        self.calendar(60)
        with mock.patch("sys.stdin.isatty", return_value=False), self.assertRaises(ig.Stop): ig.cmd_approve("001")
        with mock.patch("sys.stdin.isatty", return_value=True), mock.patch("builtins.input", return_value="001"): ig.cmd_approve("001")
        self.assertIn("001", ig.read_json("approvals.json"))

if __name__ == "__main__": unittest.main()
