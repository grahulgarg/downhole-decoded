# Downhole Decoded: automatic posting

Reels in `calendar.csv` post to @downhole_decoded by themselves, through Meta's official Instagram API.
GitHub runs the schedule, so your laptop can be off. You approve each reel once; nothing unapproved is posted.

## Set up (once, about 30 minutes)

**Keep the key out of chats, screenshots and commits.** Anyone who has it can post as you.

### 1. Make the Meta app
1. Go to https://developers.facebook.com/apps and create an app. Choose the **Business** type.
2. Add **Instagram**, then open **API setup with Unified login**.
3. Next to @downhole_decoded, press **Generate token**, log in and copy the token. It starts with `EAA`.
   Under "Configure your app", **Preview** shows when it expires. Ours says never, so there is nothing to renew.
   If the account isn't listed, add it on that page first. It must be a Creator or Business account.

You don't need App Review while the app only serves your own account.

### 2. Put this folder on GitHub
Create a repository called `downhole-decoded` and push this folder to its `main` branch.
It has to be **public**: Instagram downloads each video from a public address, and free GitHub Pages needs a public repository.
Anyone who finds the repository can therefore see reels before they post. If that matters, host `media/` elsewhere (Cloudflare R2, for example) and change `MEDIA_BASE_URL`.

### 3. Turn on GitHub Pages
Settings > Pages > Deploy from a branch > `main`, `/ (root)`.
Test it: `https://YOUR-GITHUB-NAME.github.io/downhole-decoded/media/001-perforation.mp4` should play.

### 4. Add the settings
Settings > Secrets and variables > Actions:

| Tab | Name | Value |
|---|---|---|
| Secrets | `IG_ACCESS_TOKEN` | the token from step 1 |
| Variables | `IG_USERNAME` | `downhole_decoded` |
| Variables | `MEDIA_BASE_URL` | `https://YOUR-GITHUB-NAME.github.io/downhole-decoded` |

### 5. Check it on your computer
Copy `.env.example` to `.env`, fill it in, then run `python ig.py check` (Python 3.11 or later).

## Every week
1. Add the reel's files, and fill in its row in `calendar.csv`. Times include the zone: `2027-01-03T19:00+05:30`.
2. `python ig.py approve 001` shows the video path, cover, caption and time, and asks you to confirm.
3. Commit and push. The reel posts within about half an hour of its time.

Changing the video, cover, caption or time cancels the approval, so you approve again.
A reel more than 24 hours late is skipped, not posted at a strange time.
To cancel a reel, remove its row and push before its time. A posted reel can only be deleted in the Instagram app.

## Good to know
- `python ig.py stats` needs one more permission, `instagram_manage_insights`: add it with **Edit permissions** on the same Meta page, then generate a new token.
- Because the key doesn't expire, a leaked one keeps working. If that happens, remove the app in Meta Business settings and make a new key.
- GitHub's timer can run late, and pauses in a public repository with no activity for 60 days.
- The API can't add Instagram's trending audio, change the bio or change the profile picture.
- Tested against a pretend Instagram (`python -m unittest tests/test_ig.py`), not yet with a real key.
  Run "Post due reels" by hand from the Actions tab the first time and watch the result.

Meta's documentation: https://developers.facebook.com/documentation/instagram-platform/content-publishing
