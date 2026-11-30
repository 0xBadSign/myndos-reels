#!/usr/bin/env python3
"""Render the Tolk TikTok photo carousels (1080x1920 PNG) from STORIES.md-style data.

Usage:  py tools/make_carousels.py [story-slug ...]
Needs:  pip install playwright ; python -m playwright install chromium
Photos: tolk/carousels/assets/*.jpg (see CREDITS.txt)
Output: tolk/carousels/<slug>/01.png .. 06.png (1080x1920), <slug>/tiktok/01.jpg.. (1080x1920, TikTok accepts
        only JPEG/WebP), <slug>/ig/01.jpg.. (1080x1350, 4:5 for Instagram) + caption.txt
"""
import html
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAR = ROOT / "tolk" / "carousels"
ASSETS = CAR / "assets"
HOME = pathlib.Path(r"C:\Users\Melih\Documents\tolk\tools\screenshots\real\home.png")
TMP = ROOT / "tools" / "carousel_templates"

FINAL_TOP = "Her videoya canlı Türkçe altyazı"
FINAL_BOTTOM = "App Store'da: <b>Tolk</b>"

# Each story: live (CANLI badge), viewers, slides. A slide = dict(img, pos, zoom, text, tr, orig, lang)
STORIES = [
    dict(
        slug="japon-yayinci",
        live=True,
        viewers="8,4 B",
        caption=("Amcayı bulun, tebrik edeceğim 🫖🎲 #tolk #japonya #türkiye #canlıyayın #altyazı #çeviri"),
        credits=[
            ("tokyo-bluehour.jpg", "Basile Morin", "CC BY-SA 4.0"),
            ("tokyo-kabukicho.jpg", "Basile Morin", "CC BY-SA 4.0"),
            ("cay.jpg", "eXploration Etoile", "CC0"),
            ("tavla.jpg", "Nikos Kitsakis", "CC BY 4.0"),
        ],
        slides=[
            dict(kind="cover", img="tokyo-bluehour.jpg", pos="50% 55%", zoom=1.0,
                 text="Japon yayıncı canlı yayında Türkiye'yi anlatmaya başladı… chat'te kimse anlamıyordu 😭"),
            dict(img="tokyo-kabukicho.jpg", pos="50% 50%", zoom=1.0, text="Ben de Tolk'u açtım 👀",
                 tr="Geçen ay İstanbul'a gittim.", orig="先月、イスタンブールに行きました。"),
            dict(img="cay.jpg", pos="50% 100%", zoom=1.15, text="buraya kadar her şey normal",
                 tr="Bir amca bana çay ısmarladı, para almadı.",
                 orig="あるおじさんがチャイをおごってくれて、お金を受け取らなかった。"),
            dict(img="tavla.jpg", pos="30% 25%", zoom=1.0, text="dur bekle",
                 tr="Sonra üç saat boyunca bana tavla öğretti.", orig="それから3時間もタブラを教えてくれた。"),
            dict(img="tavla.jpg", pos="20% 15%", zoom=1.7, text="Amca Türkiye'yi temsil etmiş 🫡",
                 tr="Ve her oyunda beni yendi. Bir kere bile acımadı.", orig="そして毎回、容赦なく私に勝った。"),
            dict(kind="final"),
        ],
    ),
    dict(
        slug="italyan-nine",
        live=False,
        viewers="",
        caption="Nine haklı ama 🍝 #tolk #italya #makarna #anne #altyazı #çeviri",
        credits=[
            ("pasta-pot.jpg", "Eloquence (English Wikipedia)", "Public domain"),
            ("pasta-ruffles.jpg", "Roberta Strickler", "CC BY-SA 3.0"),
            ("pasta-spaghetti-pot.jpg", "NiferO", "CC BY-SA 4.0"),
            ("pasta-noodles.jpg", "Arria Belli", "CC BY-SA 3.0"),
            ("pasta-bowl.jpg", "Nicola (Fiumicino)", "CC BY 2.0"),
        ],
        slides=[
            dict(kind="cover", img="pasta-pot.jpg", pos="50% 40%", zoom=1.0,
                 text="Annem 2 saattir İtalyan bir nineyi izliyor. Tek kelime İtalyanca bilmiyor."),
            dict(img="pasta-ruffles.jpg", pos="50% 50%", zoom=1.0, text="Altyazıyı açtım, annemi anladım",
                 tr="Kremayı koyan torunumu mirastan sildim.",
                 orig="Ho tolto dall'eredità il nipote che ci ha messo la panna.", lang="it"),
            dict(img="pasta-spaghetti-pot.jpg", pos="50% 40%", zoom=1.0, text="annem: 'aynen'",
                 tr="Makarna suyu deniz kadar tuzlu olacak. Tartışma yok.",
                 orig="L'acqua della pasta deve essere salata come il mare. Senza discussioni.", lang="it"),
            dict(img="pasta-noodles.jpg", pos="50% 50%", zoom=1.0, text="annem babama baktı 👀",
                 tr="Spagettiyi kıran bu evden çıkar.", orig="Chi spezza gli spaghetti esce da questa casa.",
                 lang="it"),
            dict(kind="nopip", img="pasta-bowl.jpg", pos="50% 60%", zoom=1.0,
                 text="Babam o akşamdan beri makarnayı kırmıyor 😭"),
            dict(kind="final"),
        ],
    ),
    dict(
        slug="kpop-idol",
        live=True,
        viewers="21 B",
        caption="Kardeşim hâlâ odasından çıkmadı 🐈 #tolk #kpop #kore #canlıyayın #altyazı #çeviri",
        credits=[
            ("kpop-arena.jpg", "Manudesu", "CC BY-SA 4.0"),
            ("kpop-lightsticks-exo.jpg", "Foxy'Stay", "CC BY-SA 4.0"),
            ("kpop-waiting.jpg", "Laura Wielo", "CC0"),
        ],
        slides=[
            dict(kind="cover", img="kpop-arena.jpg", pos="50% 50%", zoom=1.0,
                 text="Kardeşim idolünün canlı yayınını altyazısız izliyordu. Ben de Tolk'u açtım."),
            dict(img="kpop-lightsticks-exo.jpg", pos="50% 0%", zoom=1.9, text="kardeşim çığlık attı",
                 tr="Türk fanlarım, mesajlarınızı görüyorum.", orig="터키 팬 여러분, 메시지 다 보고 있어요."),
            dict(img="kpop-arena.jpg", pos="85% 95%", zoom=1.9, text="çığlık 2",
                 tr="Sizi gerçekten çok seviyorum.", orig="정말 많이 사랑해요."),
            dict(img="kpop-waiting.jpg", pos="50% 30%", zoom=1.0, text="kardeşim: 'benden bahsetmiyor'",
                 tr="Ama lütfen gece 4'te 'cevap ver' yazmayı bırakın.",
                 orig="그런데 새벽 4시에 '대답해' 쓰는 건 그만해 주세요."),
            dict(img="kpop-arena.jpg", pos="25% 30%", zoom=1.6, text="kardeşimin profil fotoğrafı: 🐈 💀",
                 tr="Özellikle profil fotoğrafı kedi olan.", orig="특히 프로필 사진이 고양이인 분."),
            dict(kind="final"),
        ],
    ),
]

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800;900&family=Bebas+Neue&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
:root{--gold:#E8C25E;--ink:#0d0c0b}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--ink)}
body{position:relative;font-family:'Inter','Segoe UI','Noto Sans JP','Noto Sans KR','Yu Gothic','Malgun Gothic','Segoe UI Emoji',sans-serif;color:#fff}
.photo{position:absolute;left:0;top:0;width:1080px;overflow:hidden;background:#000}
.photo img{width:100%;height:100%;object-fit:cover;display:block}
.photo::after{content:"";position:absolute;inset:0;background:
  linear-gradient(180deg,rgba(0,0,0,.38) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 62%,rgba(0,0,0,.45) 100%)}
.below{position:absolute;left:0;width:1080px;overflow:hidden;background:#0a0908}
.below img{width:100%;height:100%;object-fit:cover;filter:blur(46px) brightness(.28) saturate(1.15);transform:scale(1.4)}
.edge{position:absolute;left:0;width:1080px;height:3px;background:rgba(0,0,0,.85)}
.badge{position:absolute;left:56px;top:176px;display:flex;align-items:center;gap:14px;z-index:5}
.live{background:#e5262f;border-radius:10px;padding:9px 18px 9px 16px;font-weight:800;font-size:31px;letter-spacing:1.5px;display:flex;align-items:center;gap:10px;box-shadow:0 2px 10px rgba(0,0,0,.4)}
.live i{width:13px;height:13px;border-radius:50%;background:#fff;display:block}
.views{background:rgba(0,0,0,.55);border-radius:10px;padding:9px 18px;font-weight:700;font-size:30px;display:flex;align-items:center;gap:10px}
.views svg{width:32px;height:32px}
.cap{position:absolute;left:80px;width:860px;text-align:center;font-weight:900;color:#fff;z-index:6;
  -webkit-text-stroke:15px #000;paint-order:stroke fill;text-shadow:0 5px 18px rgba(0,0,0,.55);
  letter-spacing:-.5px;word-break:normal;overflow-wrap:break-word}
.cap.big{font-size:84px;line-height:1.14}
.cap.mid{font-size:80px;line-height:1.14}
.pip{position:absolute;left:60px;width:960px;bottom:290px;z-index:4;border-radius:48px;
  background:rgba(20,18,16,.93);border:2px solid rgba(255,255,255,.17);
  box-shadow:0 24px 60px rgba(0,0,0,.5);padding:30px 100px 40px 44px;backdrop-filter:blur(30px)}
.pip .logo{font-family:'Bebas Neue','Inter',sans-serif;font-size:36px;letter-spacing:3px;color:#9a948a;display:flex;align-items:center;gap:8px;margin-bottom:14px;line-height:1}
.pip .logo b{width:12px;height:12px;border-radius:50%;background:var(--gold);display:block;margin-top:16px}
.ln{margin-bottom:20px}
.ln:last-child{margin-bottom:0}
.ln .t{font-weight:700;font-size:52px;line-height:1.14;color:#fff;letter-spacing:-.4px}
.ln .o{font-size:33px;line-height:1.25;color:#cfa94d;margin-top:6px;font-weight:500}
.ln.old .t{color:#8f8b84}
.ln.old .o{color:#7d6a3b}
.final{position:absolute;inset:0;background:
  radial-gradient(900px 700px at 50% 55%,rgba(232,194,94,.14),rgba(232,194,94,0) 70%),var(--ink)}
.final .h{position:absolute;left:80px;width:860px;top:150px;text-align:center;font-weight:800;font-size:76px;line-height:1.12;letter-spacing:-1px}
.phone{position:absolute;left:250px;top:420px;width:520px;height:1090px;border-radius:78px;background:#1b1a18;padding:13px;
  box-shadow:0 0 0 3px #3a3834,0 0 0 5px #0a0a0a,0 40px 90px rgba(0,0,0,.7)}
.phone .scr{width:100%;height:100%;border-radius:66px;overflow:hidden;position:relative;background:#000}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;display:block}
.phone .isl{position:absolute;left:50%;top:14px;width:130px;height:36px;margin-left:-65px;border-radius:20px;background:#000}
.final .f{position:absolute;left:80px;width:860px;top:1560px;text-align:center;font-weight:700;font-size:58px;letter-spacing:-.5px;color:#f1ece2}
.final .f b{color:var(--gold);font-weight:900}
"""

CSS45 = r"""
html,body{height:1350px}
.badge{top:36px;left:48px}
.cap.big{font-size:72px;line-height:1.12}
.cap.mid{font-size:68px;line-height:1.12}
.cap{-webkit-text-stroke:13px #000}
.pip{bottom:44px;padding:22px 84px 28px 38px;border-radius:44px}
.pip .logo{font-size:30px;margin-bottom:8px}
.pip .logo b{margin-top:13px}
.ln{margin-bottom:14px}
.ln .t{font-size:42px;line-height:1.12}
.ln .o{font-size:27px;line-height:1.22;margin-top:4px}
.cap,.final .h,.final .f{left:110px}
.final .h{top:50px;font-size:58px}
.phone{left:340px;top:250px;width:400px;height:836px;border-radius:62px;padding:11px}
.phone .scr{border-radius:52px}
.phone .isl{width:100px;height:28px;margin-left:-50px;top:11px}
.final .f{top:1130px;font-size:50px}
"""

EYE = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M1.5 12S5.5 5 12 5s10.5 7 10.5 7-4 7-10.5 7S1.5 12 1.5 12z"/>'
       '<circle cx="12" cy="12" r="3.2"/></svg>')


def uri(p):
    return pathlib.Path(p).as_uri()


def esc(s):
    return html.escape(s, quote=False)


def img_tag(name, pos, zoom):
    return (f'<img src="{uri(ASSETS / name)}" style="object-position:{pos};'
            f'transform:scale({zoom});transform-origin:{pos}">')


def badge(story):
    if not story["live"]:
        return ""
    return (f'<div class="badge"><div class="live"><i></i>CANLI</div>'
            f'<div class="views">{EYE}{story["viewers"]}</div></div>')


def lang_font(lang):
    return {"it": "'Inter','Segoe UI',sans-serif"}.get(lang, "")


def pip(lines):
    out = ['<div class="pip"><div class="logo">TOLK<b></b></div>']
    for i, (tr, orig, old, lang) in enumerate(lines):
        cls = "ln old" if old else "ln"
        out.append(f'<div class="{cls}"><div class="t">{esc(tr)}</div><div class="o">{esc(orig)}</div></div>')
    out.append("</div>")
    return "".join(out)


def slide_html(story, idx, ratio=False):
    s = story["slides"][idx]
    kind = s.get("kind", "pip")
    H = 1350 if ratio else 1920
    body = ""
    if kind == "final":
        body = (f'<div class="final"><div class="h">{FINAL_TOP}</div>'
                f'<div class="phone"><div class="scr"><img src="{uri(HOME)}"><div class="isl"></div></div></div>'
                f'<div class="f">{FINAL_BOTTOM}</div></div>')
    elif kind == "cover":
        body = (f'<div class="photo" style="height:{H}px">{img_tag(s["img"], s["pos"], s["zoom"])}</div>'
                f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,.45),rgba(0,0,0,0) 70%);z-index:1"></div>'
                f'{badge(story)}'
                f'<div class="cap big" style="top:{300 if ratio else 430}px;font-size:{cover_size(s["text"])}px">{esc(s["text"])}</div>')
    elif kind == "nopip":
        body = (f'<div class="photo" style="height:{H}px">{img_tag(s["img"], s["pos"], s["zoom"])}</div>'
                f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,.4),rgba(0,0,0,0) 70%);z-index:1"></div>'
                f'{badge(story)}'
                f'<div class="cap mid" style="top:{450 if ratio else 640}px">{esc(s["text"])}</div>')
    else:
        # previous lines of the same story (up to 2), dimmed; newest bright
        prev = [x for x in story["slides"][:idx] if x.get("tr")][-2:]
        lines = [(x["tr"], x["orig"], True, x.get("lang")) for x in prev]
        lines.append((s["tr"], s["orig"], False, s.get("lang")))
        ph = 1000 if ratio else 1260
        body = (f'<div class="below" style="top:{ph}px;height:{H - ph}px">{img_tag(s["img"], s["pos"], 1)}</div>'
                f'<div class="photo" style="height:{ph}px">{img_tag(s["img"], s["pos"], s["zoom"])}</div>'
                f'<div class="edge" style="top:{ph - 1}px"></div>'
                f'{badge(story)}'
                f'<div class="cap mid" style="top:{130 if ratio else 330}px">{esc(s["text"])}</div>'
                f'{pip(lines)}')
    return f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>{CSS}{CSS45 if ratio else ''}</style></head><body>{body}</body></html>'


def cover_size(t):
    n = len(t)
    return 92 if n < 60 else 84 if n < 90 else 78


def main():
    wanted = set(sys.argv[1:])
    TMP.mkdir(exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        page = br.new_page(viewport={"width": 1080, "height": 1920})
        for story in STORIES:
            if wanted and story["slug"] not in wanted:
                continue
            out = CAR / story["slug"]
            out.mkdir(parents=True, exist_ok=True)
            for sub in ("tiktok", "ig"):
                (out / sub).mkdir(exist_ok=True)
            for i in range(len(story["slides"])):
                f = TMP / "_slide.html"
                for ratio in (False, True):
                    h = 1350 if ratio else 1920
                    page.set_viewport_size({"width": 1080, "height": h})
                    f.write_text(slide_html(story, i, ratio), encoding="utf-8")
                    page.goto(f.as_uri(), wait_until="networkidle")
                    page.evaluate("document.fonts.ready")
                    page.wait_for_timeout(400)
                    clip = {"x": 0, "y": 0, "width": 1080, "height": h}
                    if not ratio:
                        page.screenshot(path=str(out / f"{i + 1:02d}.png"), clip=clip)
                    dest = out / ("ig" if ratio else "tiktok") / f"{i + 1:02d}.jpg"
                    page.screenshot(path=str(dest), clip=clip, type="jpeg", quality=90)
                    print("wrote", dest)
            cc = [(f, a, l) for f, a, l in story["credits"] if l not in ("CC0", "Public domain")]
            line = story["caption"]
            if cc:
                line += "\n\nFoto: " + ", ".join(f"{a} ({l})" for _, a, l in cc) + " / Wikimedia Commons"
            (out / "caption.txt").write_text(line + "\n", encoding="utf-8")
        f = TMP / "_slide.html"
        if f.exists():
            f.unlink()
        br.close()


if __name__ == "__main__":
    main()
