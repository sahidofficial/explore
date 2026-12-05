# Khalivo LinkedIn media tools

Makes the images and short videos attached to the LinkedIn posts on Md Sahidul Islam's profile and the Khalivo company page.

- `make_media.py spec.json OUTDIR` builds everything in a spec:
  - `cards`: 1080x1350 PNG image cards in the dark Khalivo style (for the 2 PM posts)
  - `videos`: 1080x1920 narrated motion videos, 40 to 55 seconds, with captions and a soft music bed (for the 7 PM posts)
- `template.html` is the video template. `photo_sq.jpg` is Sahid's profile photo.
- `example-spec-2026-12-05.json` is a full working example (4 cards, 5 videos). The spec format is at the top of `make_media.py`.

Setup in a fresh workspace:

```
pip install --break-system-packages kokoro-onnx soundfile playwright
python3 make_media.py spec.json out/
```

The voice model (Kokoro, voice am_michael) downloads from GitHub on first run. Chromium comes from /opt/pw-browsers.

Finished files go in `linkedin-media/YYYY-MM/` and are attached in Buffer with
`https://raw.githubusercontent.com/sahidofficial/explore/main/linkedin-media/YYYY-MM/<file>`.

Rules: no em dashes or double dashes, no client names, example numbers labelled "Example data".
