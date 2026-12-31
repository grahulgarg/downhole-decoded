import json, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import approve, ig
NOW = datetime(2027, 1, 5, 6, 0, tzinfo=timezone.utc)      # 11:30 in India


class Approve(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.old = ig.ROOT; ig.ROOT = Path(self.tmp.name)
        for d in ("media", "captions", "state"): (ig.ROOT / d).mkdir()
        for i in ("001", "002"):
            (ig.ROOT / f"media/{i}.mp4").write_bytes(b"v"); (ig.ROOT / f"captions/{i}.txt").write_text("c")
        (ig.ROOT / "calendar.csv").write_text("id,publish_at,title,video,cover,caption\n"
            "001,2027-01-01T19:00+05:30,A,media/001.mp4,,captions/001.txt\n002,2027-01-05T19:00+05:30,B,media/002.mp4,,captions/002.txt\n")
        (ig.ROOT / "state/published.json").write_text(json.dumps({"001": {"posted_at": "2027-01-01T13:40:00+00:00"}}))
    def tearDown(self): ig.ROOT = self.old; self.tmp.cleanup()

    def test_only_unposted_reels_wait(self): self.assertEqual([r["id"] for r in approve.waiting(NOW)], ["002"])
    def test_free_slot_is_today_when_free(self): self.assertEqual(approve.free_slot([], NOW).isoformat(), "2027-01-05T19:00:00+05:30")
    def test_free_slot_skips_taken_and_late(self):
        self.assertEqual(approve.free_slot([NOW], NOW).day, 6)
        self.assertEqual(approve.free_slot([], NOW + timedelta(hours=7, minutes=10)).day, 6)
    def test_move_changes_only_that_reel(self):
        approve.move("002", approve.free_slot([NOW], NOW)); r = ig.rows()
        self.assertEqual((r[0]["publish_at"], r[1]["publish_at"]), ("2027-01-01T19:00+05:30", "2027-01-06T19:00+05:30"))
    def test_tidy_archives_old_posted_only(self):
        self.assertEqual(approve.tidy(NOW), ["media/001.mp4"])
        self.assertTrue((ig.ROOT / "studio/archive/001.mp4").is_file() and (ig.ROOT / "media/002.mp4").is_file())
    def test_private_text_is_caught(self):
        self.assertEqual(approve.private_text("+ hello Secret.Name", ["secret.name", ""]), ["secret.name"])
        self.assertTrue(approve.private_text("+EAA" + "x1" * 30, [])); self.assertFalse(approve.private_text("+ fine", ["secret.name"]))


if __name__ == "__main__": unittest.main()
