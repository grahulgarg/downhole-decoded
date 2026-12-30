# Downhole Decoded

Funny animated reels that explain oil and gas to curious, educated people who aren't in the industry.
Instagram: @downhole_decoded. This folder makes the reels and posts them on a schedule. README.md has the setup.

## Where things stand (30 December 2026)
- Reel 001 (perforation, 69 s) is finished and **not posted**. 3 January 19:00 IST in the calendar is a suggestion.
- The owner liked its caption. With this system the custom cover works too.
- Reels 002 to 005 are ideas only.
- Not done yet: Meta app, GitHub repository, keys, and the profile picture and bio (the owner sets those in the app).
  Picture: `media/downhole_decoded_profile.png`. Name: `Downhole Decoded | Oil & Gas`. Bio:
  "How oil & gas really works 🛢️ / Real engineering. Questionable jokes. / Starring Kevin, an oil drop with no elbows."
- vidIQ is also connected to this account, for stats. Don't schedule the same reel in both places.

## Rules
- `ig.py approve` is the owner's step. Never run it, answer its prompt, or edit `state/approvals.json`.
- Never ask for, print, read aloud or commit a key. The owner types keys into `.env` or GitHub themselves.
- Don't edit `state/published.json` by hand: it stops reels posting twice.
- No auto-follow, auto-like or mass-comment bots.
- Look up engineering figures before using them, and keep the source. In oilfield units M means thousand, MM million.
- Don't clone real people's voices or use copyrighted characters, clips or songs.

## The cast (`studio/reel/art.py`)
- **Kevin:** yellow oil drop, blue cap, excitable. Voice am_puck, pitched up.
- **The flatmate:** brown drop, round glasses, half-closed eyes, deadpan. Voice am_michael, pitched up.
- **The Pipe:** teal steel, crown, pearls, a diva. Voice bf_emma.
- **The Gun:** red, pixel sunglasses, very confident. Voice am_fenrir, pitched down.
- **Narrator:** dry British documentary. Voice bm_george.

## Reel format
1080x1920, 30 fps, 45 to 70 s. A question on the first frame, a joke at least every 6 s, one idea per scene,
and a last line that runs into the first. Keep faces and text between y 210 and y 1500 and left of x 950.
No more than one full-screen flash per second.

## Making a reel (`studio/reel/`)
1. `voice.py`: the script is the list `L`. Writes `voice.wav` and `voice.json` with word times.
2. `reel.py`: one function per scene, timed from the voice lines. `python reel.py still p 0 2 5` writes contact sheets
   to look at; `python reel.py seg` renders `silent.mp4`.
3. `snd.py`: music and effects, timed from the same lines. Writes `mix.wav`.
4. Join, at -14 LUFS:
   `ffmpeg -i silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 128k -use_editlist 0 -movflags +faststart out.mp4`

The scripts are written for reel 001. For a new one, copy the folder, keep `art.py`, and replace the lines and scenes.

Needs ffmpeg, the Archivo Black font, and `pip install cairocffi opencv-python-headless numpy scipy soundfile kokoro-onnx sherpa-onnx`.
Put these beside the scripts:
- `kokoro.onnx` and `voices.bin`: https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
  (published as `kokoro-v1.0.onnx` and `voices-v1.0.bin`)
- `asr/`: sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8, https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models

Made on Linux and not tried on Windows: use WSL or a cloud session, because `reel.py` uses fork and cairo needs its library.
`studio/linkedin/` holds the two serious perforation videos: `film.py` (16:9) and `film2.py` (4:5, technical).
