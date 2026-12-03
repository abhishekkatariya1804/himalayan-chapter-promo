# The Himalayan Chapter: Promo Kit

Posters, reels and brand assets for **The Himalayan Chapter**, a café by Nostalgia Co. Collective (Balaknath Road, Upper Tapovan, Rishikesh).

> **Start here:** read [`BRAND.md`](BRAND.md) and [`CLAUDE.md`](CLAUDE.md) before designing anything.
> The logo `brand/logo_master.png` must always be used exactly as supplied. Only proportional scaling is allowed.

## What's inside

| Folder | What |
|---|---|
| `brand/` | Master logo, café photos, Instagram screenshots, reference posters |
| `BRAND.md` | Brand book: who we are, voice, events, menu, colours, poster style |
| `assets/` | Event-specific images (e.g. `assets/harshit/` host photos) |
| `fonts/`, `fonts.css` | Local copies of the Google Fonts used (Cinzel, Cormorant Garamond, Josefin Sans, Permanent Marker, Caveat, Yellowtail, Kaushan Script, Barlow Condensed) |
| `templates/` | HTML poster/video templates, rendered with Playwright |
| `scripts/` | Render and build scripts |
| `events/` | Final deliverables per event, e.g. `events/2026-12-03-open-mic/` |

## Templates

| Template | Style | Render |
|---|---|---|
| `templates/openmic3.html` | **Artistic collage** (cream paper, torn watercolour, sketched guitar, taped photo), like the 19 Nov poster | `node scripts/render_openmic3.js` |
| `templates/openmic2.html` | **Full-bleed photo** night poster with brush title, like the 22 Oct and 13 Oct posters | `node scripts/render_openmic2.js` |
| `templates/openmic.html` | Moonlit night scene with an arch photo frame | `node scripts/render_openmic.js` |
| `templates/poster.html` | Green and gold monthly lineup and single-event posters, reading from `events.js` | `node scripts/render_posters.js` |
| `templates/website_launch.html` | Website launch reel (real site in a phone mockup) | `node scripts/render_website_launch.js video`, music: `python3 scripts/make_music.py 44 out/launch/music.wav` |
| `templates/reel_overlay.html` | Text overlays for reels (scenes s1–s7) | `node scripts/render_overlays.js` |

Event text (title, date, time, host, photo) is currently written inside each template. Copy a template, edit the text, and render. Outputs go to `out/` (git-ignored); copy the finals into `events/<date>-<name>/`.

## Building a reel

1. Edit `templates/reel_overlay.html` with the new captions, then run `node scripts/render_overlays.js`.
2. Run `scripts/build_reel.sh <audio_clip> <end_card_poster> <out.mp4> "<clip>|<start>|<dur>|reel/sN.png" ...`. See the script header for details. Only one audio track is used, and close-ups of the singer are placed at the same timestamps as the audio so lip-sync holds.

## Requirements

Node with `playwright` (Chromium), `ffmpeg`, Python 3 with Pillow.

## Contact used on materials

Bookings: +91 83075 70870 · Instagram @thehimalayanchapter_tapovan · nostalgiaco.in
