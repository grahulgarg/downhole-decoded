---
name: daily-reel
description: Make the next Downhole Decoded reel from topic to finished film, ready for the owner to approve. Use for "make today's reel", "next reel", and the daily scheduled run.
---
# Daily reel

Make one reel that a stranger watches to the end, laughs at, and learns something true from. Then stop: the owner approves.

## Never
- Post, run `ig.py approve` or `approve.cmd`, or touch `state/`. Don't commit or push: approving does that.
- Use real people's voices, copyrighted characters, clips, songs or logos. Download anything new without asking.
- Name any other account of the owner. The repository is public.
- Make a joke of victims, a nationality, a religion or a real person. Dark humour aims at plans, companies, machines and officials.
  If people died, say so plainly, once, and keep the jokes away from that moment.

## 0. Is one needed?
`python ig.py list`. If three or more reels wait for approval, make nothing; say which are waiting. If a half-made folder
exists in `studio/reels/`, finish that one. The new number is the highest number in `calendar.csv` and `studio/reels/` plus one.

## 1. Topic (`studio/topics.csv`, `studio/lessons.md`)
Take the best `next` row. Not the same `kind` as yesterday, not a `style` used in the last two reels. News may jump the queue
if it is solid and safe to joke about. Keep 20 `next` rows in the bank: add ideas when it drops below.

## 2. Facts first: `facts.md`
Search, open the sources and read the passage. Prefer papers, regulators, company or museum records over blogs. Two sources for
anything surprising. Table rows look like `| F1 | claim | what the source says, with page |`, with each address above the table.
At least five facts. Do the sums yourself (dates, units; oilfield M is thousand, MM million). If a famous story turns out false
or unsure, say so in the reel: that is often the better joke. The bank's hooks are ideas, not facts.

## 3. Script: `script.json` (copy the shape from `studio/reels/002-nuke`)
- 50 to 62 s, about 140 to 165 words, two to four voices, lines under 14 words where possible.
- Line 1: the absurd true fact, understandable without sound. No greeting, no "did you know".
- Every 6 s a joke or a turn. Every 2 to 3 s a new picture. One moment of silence before the biggest hit.
- One real explanation in the middle: how it works, with one everyday comparison (a straw, a bath, a kettle).
- One fact worth telling a friend. One twist after the viewer thinks it is over. Last line runs into the first.
- Every line has `fact`: an id from `facts.md`, or `joke`. `say` is for the voice (spell out numbers), `show` for the caption.
- Voices: narrator bm_george; Kevin am_puck; flatmate am_michael; diva bf_emma or af_bella; official am_onyx; am_fenrir.
Read it as a bored stranger. Cut anything that is neither funny nor useful.

## 4. Pictures: `scenes.js`
`python studio/engine/make.py NNN look` records the voices and draws a contact sheet to `build/sheet.png`. Time everything from the voice:
`A('b1')` start of a line, `Z('b1')` end, `wt('b1','word')` when a word is said.
Helpers are in `studio/engine/kit.js`; looks are in `studio/engine/styles/`:
- `poster` propaganda print (example: reel 002). `toon` Kevin's cartoon world. `diorama` 3D cutaway model.
- `studio/engine/demo/scenes.js` shows toon and diorama in a few lines.
- `newsreel` (scratched silent film), `dossier` (secret file, stamps, string and photos) and `charts` (big moving numbers) do not exist yet.
  Build one as `styles/<name>.js` when a topic needs it, and add it to the import map in `studio/engine/page.html`.
Rules: first frame has a title of at most six words and a face or a thing in trouble. Faces and text between y 210 and 1500,
left of x 950. Captions sit at y 1390: keep that strip quiet. Everything moves a little. Vary close, wide, underground and from above.
No more than one full-screen flash per second. `cover(c)` is a clean poster: at most five big words, readable very small, nothing important
above y 260 or below y 1650.

## 5. Sound: `sound.json`
Something on every cut and every joke, quieter than the voice. Beds: march, sneaky, drive, dread, elegy. Effects are listed in `sound.py`.
Long noises (fire, drill, wind, sizzle) are only a hint under a voice: gain 0.08 to 0.16. The owner heard crackle and buzz in the first
version of reel 002, so any SOUND PROBLEM line must be fixed, never explained away. Change the bed with the mood, and cut to silence before the big hit.

## 6. Caption: `caption.txt`
First line stands alone as a hook. Then two or three lines with one extra fact that is not in the reel, who to send it to,
the source, and up to five hashtags. No engagement bait such as "comment YES".

## 7. Make and check
`python studio/engine/make.py NNN` (sound only again: `make.py NNN mix`). It records, draws, mixes, checks, and fills in the calendar.
Fix every FAIL. Then look, really look, at full-size stills (`node studio/engine/render.mjs studio/reels/NNN-x stills 0 1.2 ...`) of the
first frame, each joke, each number and the last frame, and at `build/cover.jpg`. Look for text over text, cut-off words, faces behind
labels, numbers that differ from `facts.md`, and scenes where nothing happens.
Write `review.md`. Line 1 is `PASS` or `NOT YET`, then a score out of 10 for hook, clarity, humour, pictures and truth, with a
reason for each. Under 8 anywhere: improve it and look again. After three rounds, hand it over and say plainly what is still weak.

## 8. Hand over
In `topics.csv` set the row to `made` with its number. Send the owner `media/NNN-x.mp4` with SendUserFile, and say in a few plain
sentences: what it is about, when it would post, anything you were unsure of, and: "Double-click `approve.cmd` to approve it."

## Mondays
Get the reels' numbers from vidIQ (Instagram post analytics, about 5 credits; free plan, so once a week only). Add up to three lines to
`studio/lessons.md`, each with its number. Compare average watch time, skips at the start, shares and saves. Don't conclude from one reel.
