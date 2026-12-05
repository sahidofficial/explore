"""Make LinkedIn media for Sahid / Khalivo from one JSON spec.

Usage:
  python3 make_media.py spec.json OUTDIR

spec.json:
{
  "cards": [   # 1080x1350 PNG image cards (dark Khalivo style), for the 2 PM posts
    {"id": "DEC10I", "kind": "Tracking tip", "pill": "GA4 · Key events",
     "title": "Short headline, max about 8 words",
     "blocks": [["Label", "One or two short sentences.", false],
                ["Label", "...", false],
                ["Label", "The takeaway, shown highlighted.", true]],
     "chips": ["GA4", "GTM", "Google Ads"]}
  ],
  "videos": [  # 1080x1920 narrated motion videos, 40 to 55 s, for the 7 PM posts
    {"id": "DEC10V", "hook_tag": "Tracking tip",   # or "A real project" for project stories
     "step_word": "Step",                           # label above each step: Step / Check / Tool
     "hook":    ["Spoken hook sentence.", VISUAL],
     "problem": ["Spoken problem, 2 short sentences.", VISUAL],
     "intro":   "I'm Sahid. Here's how ..., in three steps.",
     "steps":   [["Step one. ...", VISUAL + tag/title], ["Step two. ...", ...], ["Step three. ...", ...]],
     "lesson":  ["One sentence lesson.", "word from that sentence to highlight"],
     "cta":     "Open question? Tell me in the comments. I'm Sahid. Follow for more tracking fixes.",
     "cta_big": "Short version of the question"}
  ]
}

VISUAL is an object with "type" and fields (steps also need "tag" and "title"):
  compare: left [text, good|bad|neutral], right [text, ...], after_phrase (words in the spoken text), join
  xlist:   title, items [3 short items]          (red crosses)
  list:    items [2 to 3 short items]            (green ticks)
  chips:   items [3 to 4 short items], label
  flow:    nodes [3 to 4 short items]
  table:   head [2 headers], rows [[a, b], ...], good (value to tick)
  card:    card_title, lines [1 to 3], buttons [0 to 2]
  grid:    n, icon (person|cursor|site), label, after_phrase, hi [indexes], hi_label, bad (bool), note
  toggle:  label, on_phrase (words in the spoken text)
Spoken text becomes the captions. Never use em dashes or double dashes. Label example numbers "Example data".
"""
import base64, glob, html, json, os, re, subprocess, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")
CHROME = CHROME[0] if CHROME else None
PHOTO = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(HERE, "photo_sq.jpg"), "rb").read()).decode()
E = html.escape
SAY = {r"\bSahid\b": "Saheed", r"\bB2B\b": "B to B", r"\bGA4\b": "G A 4", r"\bdataLayer\b": "data layer",
       r"\bClickCease\b": "Click Cease", r"\bComplianz\b": "Compliance", r"\bEU\b": "E U", r"\bUAE\b": "U A E",
       r"\bStape\b": "Stayp", r"\bgclid\b": "G click I D", r"\bGTM\b": "G T M", r"\bCAPI\b": "Cappy", r"\bUET\b": "U E T",
       r"\bCMP\b": "C M P", r"\bROAS\b": "row as", r"\bKSA\b": "K S A"}

# ---------------- image cards ----------------
def card_html(c):
    blocks = "".join(f'<div class="card{" res" if hi else ""}"><div class="lab">{E(l)}</div><div class="txt">{E(t)}</div></div>'
                     for l, t, hi in c["blocks"])
    chips = "".join(f'<span class="chip">{E(x)}</span>' for x in c.get("chips", []))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:#0b1b2b;font-family:Inter,sans-serif;color:#fff;position:relative;overflow:hidden}}
.net{{position:absolute;right:0;top:0}}
.head{{position:absolute;left:84px;top:76px;display:flex;align-items:center;gap:18px}}
.logo{{width:56px;height:56px;border-radius:12px;background:#22d3a8;color:#0b1b2b;font-weight:600;font-size:34px;display:flex;align-items:center;justify-content:center}}
.brand{{font-size:32px;font-weight:600}} .sep{{width:1px;height:30px;background:#1b3348;margin:0 4px}} .kind{{font-size:26px;color:#93a7bc}}
.pill{{position:absolute;left:84px;top:184px;border:1px solid #1b3348;border-radius:28px;padding:12px 24px;font-size:24px;color:#c9d6e3;display:flex;align-items:center;gap:14px}}
.dot{{width:10px;height:10px;border-radius:50%;background:#22d3a8}}
.main{{position:absolute;left:84px;top:270px;width:912px}}
h1{{width:912px;margin-bottom:44px;font-size:62px;line-height:1.12;font-weight:600;letter-spacing:-1px}}
.blocks{{width:912px;display:flex;flex-direction:column;gap:20px}}
.card{{background:#10263a;border:1px solid #132a3f;border-radius:20px;padding:30px 36px}}
.card.res{{background:#0f2e2e;border-color:#133d39}}
.lab{{color:#22d3a8;font-size:24px;font-weight:600;margin-bottom:10px}}
.txt{{color:#dce6f0;font-size:29px;line-height:1.38}} .res .txt{{color:#fff}}
.chips{{display:flex;gap:12px;margin-top:6px;flex-wrap:wrap}}
.chip{{background:#e8eef4;color:#0b1b2b;border-radius:8px;padding:9px 18px;font-size:24px;font-weight:500}}
.foot{{position:absolute;left:0;right:0;top:1200px;border-top:2px solid #1b3348;height:150px}}
.av{{position:absolute;left:84px;top:34px;width:84px;height:84px;border-radius:50%;border:3px solid #22d3a8;overflow:hidden}}
.av img{{width:100%;height:100%;object-fit:cover}}
.nm{{position:absolute;left:188px;top:44px;font-size:28px;font-weight:600}} .rl{{position:absolute;left:188px;top:84px;font-size:22px;color:#93a7bc}}
.rt{{position:absolute;right:84px;top:48px;text-align:right}} .rt b{{font-size:22px;font-weight:600;display:block}} .rt span{{font-size:21px;color:#93a7bc}}
</style></head><body>
<svg class="net" width="330" height="240" viewBox="0 0 330 240"><g stroke="#13384a" stroke-width="2" fill="none"><path d="M78 86 L190 62 L270 210 M190 62 L330 110 M190 62 L170 0 M270 210 L330 120 M78 86 L40 0"/></g><g fill="#16494d"><circle cx="78" cy="86" r="5"/><circle cx="190" cy="62" r="8"/><circle cx="270" cy="206" r="5"/></g></svg>
<div class="head"><div class="logo">K</div><div class="brand">Khalivo</div><div class="sep"></div><div class="kind">{E(c.get("kind", "Tracking tip"))}</div></div>
<div class="pill"><span class="dot"></span>{E(c["pill"])}</div>
<div class="main"><h1>{E(c["title"])}</h1><div class="blocks" id="b">{blocks}<div class="chips">{chips}</div></div></div>
<div class="foot"><div class="av"><img src="{PHOTO}"></div><div class="nm">Md Sahidul Islam</div>
<div class="rl">Founder, Khalivo · Tracking &amp; Growth Partner</div><div class="rt"><b>Save this post</b><span>khalivo.com</span></div></div>
</body></html>"""

def make_cards(cards, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for c in cards:
            pg = b.new_page(viewport={"width": 1080, "height": 1350})
            pg.set_content(card_html(c)); pg.wait_for_timeout(300)
            bottom = pg.evaluate("document.getElementById('b').getBoundingClientRect().bottom")
            path = os.path.join(out, c["id"] + ".png"); pg.screenshot(path=path); pg.close()
            if bottom > 1180: raise SystemExit(f"{c['id']}: text runs into the footer ({bottom:.0f}px). Shorten it.")
            print("card", path)
        b.close()

# ---------------- videos ----------------
def sections(v):
    out = [("hook", v["hook"][0]), ("problem", v["problem"][0]), ("intro", v["intro"])]
    out += [(f"step{i+1}", s[0]) for i, s in enumerate(v["steps"])]
    return out + [("lesson", v["lesson"][0]), ("cta", v["cta"])]

def make_voice(v, d, kokoro):
    import numpy as np, soundfile as sf
    os.makedirs(f"{d}/voice", exist_ok=True); meta = []
    for i, (key, text) in enumerate(sections(v)):
        say = text
        for a, b2 in SAY.items(): say = re.sub(a, b2, say)
        s, sr = kokoro.create(say, voice="am_michael", speed=1.0, lang="en-us")
        a = np.abs(s); idx = np.where(a > 0.01)[0]
        if len(idx): s = s[max(0, idx[0] - 240): min(len(s), idx[-1] + 2400)]
        fn = f"{i+1:02d}-{key}.wav"; sf.write(f"{d}/voice/{fn}", s, sr)
        meta.append(dict(key=key, file=fn, text=text, dur=round(len(s) / sr, 3)))
    json.dump(meta, open(f"{d}/voice/meta.json", "w"), indent=1)
    return meta

def build_html(v, d, meta):
    data = dict(sections=[dict(key=m["key"], text=m["text"], dur=m["dur"]) for m in meta],
                hook_text=v["hook"][0], hook_visual=v["hook"][1], problem_visual=v["problem"][1],
                steps=[dict(s[1]) for s in v["steps"]], lesson=list(v["lesson"]), cta_big=v["cta_big"],
                cta_follow="Follow for more tracking fixes", cta_follow_phrase="Follow for more",
                step_word=v.get("step_word", "Step"), photo=PHOTO, hook_tag=v.get("hook_tag", "Tracking tip"))
    T = open(os.path.join(HERE, "template.html")).read()
    open(f"{d}/video.html", "w").write(T.replace("/*DATA*/null", json.dumps(data)))

def render(v, d, meta, out, fps=30):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(f"file://{d}/video.html"); pg.wait_for_timeout(500)
        info = pg.evaluate("({dur: VIDEO.duration, starts: VIDEO.starts})")
        b64 = pg.evaluate("""async () => { const sr = 48000; const ctx = new OfflineAudioContext(2, Math.ceil(sr * VIDEO.duration), sr);
          buildAudio(ctx); const buf = await ctx.startRendering(); const L = buf.getChannelData(0), R = buf.getChannelData(1);
          const out = new Int16Array(L.length * 2); for (let i = 0; i < L.length; i++) { out[2*i] = Math.max(-1, Math.min(1, L[i])) * 32767; out[2*i+1] = Math.max(-1, Math.min(1, R[i])) * 32767; }
          let s = ''; const u8 = new Uint8Array(out.buffer); for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s); }""")
        with wave.open(f"{d}/music.wav", "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(base64.b64decode(b64))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps), f"{d}/silent.mp4"], stdin=subprocess.PIPE)
        for f in range(int(info["dur"] * fps)):
            pg.evaluate(f"seek({f/fps})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); ff.wait(); b.close()
    starts = info["starts"]; inputs, filt = [], []
    for i, m in enumerate(meta):
        inputs += ["-i", f"{d}/voice/{m['file']}"]; ms = int(starts[i] * 1000)
        filt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
    k = len(meta)
    filt.append("".join(f"[v{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0,loudnorm=I=-16:TP=-1.5[voice]")
    filt.append(f"[{k}:a]volume=0.22[mus]"); filt.append("[voice][mus]amix=inputs=2:normalize=0:duration=longest[a]")
    path = os.path.join(out, v["id"] + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-i", f"{d}/music.wav", "-i", f"{d}/silent.mp4",
                    "-filter_complex", ";".join(filt), "-map", f"{k+1}:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-ar", "48000", "-movflags", "+faststart", "-shortest", path], check=True)
    print("video", path, round(info["dur"], 1), "s")

def get_kokoro(cache="/tmp/kokoro"):
    os.makedirs(cache, exist_ok=True)
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not os.path.exists(f"{cache}/{f}"): subprocess.run(["curl", "-sSL", "-o", f"{cache}/{f}", base + f], check=True)
    from kokoro_onnx import Kokoro
    return Kokoro(f"{cache}/kokoro-v1.0.onnx", f"{cache}/voices-v1.0.bin")

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
    txt = json.dumps(spec, ensure_ascii=False)
    if re.search("[—–]|--", txt): raise SystemExit("Spec contains an em dash, en dash or double dash. Remove it.")
    if spec.get("cards"): make_cards(spec["cards"], out)
    if spec.get("videos"):
        kok = get_kokoro()
        for v in spec["videos"]:
            d = f"/tmp/vidwork/{v['id']}"; os.makedirs(d, exist_ok=True)
            meta = make_voice(v, d, kok); build_html(v, d, meta); render(v, d, meta, out)
