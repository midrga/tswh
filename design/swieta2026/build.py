import sys, pathlib
from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).parent
OUT = D / "out"; OUT.mkdir(exist_ok=True)
FMT = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080)}
# bezpieczne marginesy (góra, dół) – w 9:16 strefy interfejsu Stories/Reels
SAFE = {"9x16": (250, 330), "4x5": (64, 64), "1x1": (56, 56)}

FONTS = """/* red-hat-display-latin-400-normal */
@font-face {
  font-family:RH;
  font-style: normal;
  font-display: swap;
  font-weight: 400;
  src: url(assets/red-hat-display-latin-400-normal.woff2) format('woff2');
}
/* red-hat-display-latin-ext-400-normal */
@font-face {
  font-family:RH;
  font-style: normal;
  font-display: swap;
  font-weight: 400;
  src: url(assets/red-hat-display-latin-ext-400-normal.woff2) format('woff2');
}
/* red-hat-display-latin-700-normal */
@font-face {
  font-family:RH;
  font-style: normal;
  font-display: swap;
  font-weight: 700;
  src: url(assets/red-hat-display-latin-700-normal.woff2) format('woff2');
}
/* red-hat-display-latin-ext-700-normal */
@font-face {
  font-family:RH;
  font-style: normal;
  font-display: swap;
  font-weight: 700;
  src: url(assets/red-hat-display-latin-ext-700-normal.woff2) format('woff2');
}
/* red-hat-display-latin-900-normal */
@font-face {
  font-family:RH;
  font-style: normal;
  font-display: swap;
  font-weight: 900;
  src: url(assets/red-hat-display-latin-900-normal.woff2) format('woff2');
}
/* red-hat-display-latin-ext-900-normal */
@font-face {
  font-family:RH;
  font-style: normal;
  font-display: swap;
  font-weight: 900;
  src: url(assets/red-hat-display-latin-ext-900-normal.woff2) format('woff2');
}
/* fraunces-latin-600-normal */
@font-face {
  font-family:FR;
  font-style: normal;
  font-display: swap;
  font-weight: 600;
  src: url(assets/fraunces-latin-600-normal.woff2) format('woff2');
}
/* fraunces-latin-ext-600-normal */
@font-face {
  font-family:FR;
  font-style: normal;
  font-display: swap;
  font-weight: 600;
  src: url(assets/fraunces-latin-ext-600-normal.woff2) format('woff2');
}
/* fraunces-latin-700-normal */
@font-face {
  font-family:FR;
  font-style: normal;
  font-display: swap;
  font-weight: 700;
  src: url(assets/fraunces-latin-700-normal.woff2) format('woff2');
}
/* fraunces-latin-ext-700-normal */
@font-face {
  font-family:FR;
  font-style: normal;
  font-display: swap;
  font-weight: 700;
  src: url(assets/fraunces-latin-ext-700-normal.woff2) format('woff2');
}
/* fraunces-latin-600-italic */
@font-face {
  font-family:FR;
  font-style: italic;
  font-display: swap;
  font-weight: 600;
  src: url(assets/fraunces-latin-600-italic.woff2) format('woff2');
}
/* fraunces-latin-ext-600-italic */
@font-face {
  font-family:FR;
  font-style: italic;
  font-display: swap;
  font-weight: 600;
  src: url(assets/fraunces-latin-ext-600-italic.woff2) format('woff2');
}
/* caveat-latin-700-normal */
@font-face {
  font-family:CV;
  font-style: normal;
  font-display: swap;
  font-weight: 700;
  src: url(assets/caveat-latin-700-normal.woff2) format('woff2');
}
/* caveat-latin-ext-700-normal */
@font-face {
  font-family:CV;
  font-style: normal;
  font-display: swap;
  font-weight: 700;
  src: url(assets/caveat-latin-ext-700-normal.woff2) format('woff2');
}
"""
BASE = FONTS + """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:var(--w);height:var(--h);overflow:hidden}
body{font-family:RH;color:#1E1A17;-webkit-font-smoothing:antialiased}
.page{position:relative;width:var(--w);height:var(--h);display:flex;flex-direction:column;
  padding:var(--st) 64px var(--sb)}
.logo{font-family:RH;font-weight:900;letter-spacing:.16em;font-size:30px;text-transform:uppercase}
.logo b{font-family:FR;font-style:italic;font-weight:600;letter-spacing:0;font-size:30px;margin:0 6px}
.kicker{font-weight:700;letter-spacing:.2em;text-transform:uppercase;font-size:24px}
.h1{font-family:FR;font-weight:700;line-height:1.02;letter-spacing:-.01em}
.btn{display:inline-block;background:#3E8C43;color:#fff;font-weight:900;font-size:30px;
  padding:20px 40px;border-radius:14px;letter-spacing:.02em}
"""

LOGO = '<div class="logo">Pieczone<b>&amp;</b>Wędzone</div>'
# minimalny tekst: 34 px przy 1080 szer. (~12 px w telefonie)

# pasek na dole: bez dat i terminów wysyłki (zakaz z 1.12) – tylko fakty sprawdzone na stronie sklepu
STRIP = "Darmowa dostawa od <i>100 zł</i> · ocena sklepu <i>4,7/5</i>"

def offer(fmt, dark, h1, c1, c2, strip=STRIP):
    # c = (zdjęcie, pozycja tła, skala tła, nazwa, liczba wyrobów, cena, oszczędność)
    S = {"9x16": dict(h1=92, nm=48, sub=36, pr=84, bd=150, strip=40),
         "4x5": dict(h1=92, nm=44, sub=34, pr=74, bd=150, strip=36),
         "1x1": dict(h1=76, nm=40, sub=34, pr=64, bd=132, strip=34)}[fmt]
    fg = "#F6EFE3" if dark else "#1E1A17"; acc = "#E0B65A" if dark else "#7A1F2B"
    cardbg = "#2A2420" if dark else "#fff"
    bg = ("radial-gradient(120% 80% at 50% 0%,#3a2f28 0%,#1E1A17 65%)" if dark else "linear-gradient(#F6EFE3,#EFE4D2)")
    ratio = {"9x16": "1/1", "4x5": "4/5", "1x1": "4/3"}[fmt]
    def card(c):
        img, pos, scale, name, n, price, save = c
        return f"""<div class="card"><div class="ph" style="background-image:url(assets/{img});background-position:{pos};background-size:{scale}">
          <div class="bd">{save} zł<br><span>taniej</span></div></div>
          <div class="tx"><div class="nm">{name}</div><div class="sb">{n}</div><div class="pr">{price} zł</div></div></div>"""
    vert = fmt == "9x16"
    return f"""<style>
.cards{{display:flex;flex-direction:{'column' if vert else 'row'};gap:{40 if vert else 28}px;margin-top:40px}}
.card{{flex:1;background:{cardbg};border-radius:24px;overflow:hidden;display:flex;flex-direction:{'row' if vert else 'column'};box-shadow:0 18px 40px rgba(0,0,0,.2)}}
.ph{{position:relative;{'width:46%;flex:0 0 46%;aspect-ratio:4/5' if vert else f'width:100%;aspect-ratio:{ratio}'}}}
.tx{{padding:{'0 34px' if vert else '22px 28px 26px'};display:flex;flex-direction:column;justify-content:center}}
.nm{{font-family:FR;font-weight:700;font-size:{S['nm']}px;line-height:1.05}}
.sb{{font-size:{S['sub']}px;opacity:.75;margin-top:6px}}
.pr{{font-weight:900;font-size:{S['pr']}px;color:{acc};margin-top:8px;line-height:1}}
.bd{{position:absolute;top:18px;right:18px;width:{S['bd']}px;height:{S['bd']}px;border-radius:50%;background:#7A1F2B;color:#fff;
  display:flex;flex-direction:column;justify-content:center;align-items:center;font-weight:900;font-size:{int(S['bd']*.24)}px;line-height:1;
  transform:rotate(-8deg);box-shadow:0 8px 18px rgba(0,0,0,.35);border:3px solid rgba(255,255,255,.85)}}
.bd span{{font-weight:700;font-size:.62em;margin-top:4px}}
.strip{{margin-top:auto;padding-top:30px;font-size:{S['strip']}px;font-weight:700;display:flex;gap:14px;align-items:center}}
.strip i{{font-style:normal;color:{acc}}}
</style>
<div class="page" style="background:{bg};color:{fg}">
 {LOGO}
 <div class="h1" style="font-size:{S['h1']}px;margin-top:26px">{h1}</div>
 <div class="cards">{card(c1)}{card(c2)}</div>
 <div class="strip"><span>{strip}</span></div>
</div>"""

def hero(fmt, img, pos, h1, line, quote=False):
    S = {"9x16": (112, 40), "4x5": (100, 38), "1x1": (86, 36)}[fmt]
    q = ('<span style="color:#C9A24A">„</span>' + h1 + '<span style="color:#C9A24A">”</span>') if quote else h1
    style = "font-style:italic;font-weight:600" if quote else ""
    return f"""<style>
.bgp{{position:absolute;inset:0;background:url(assets/{img}) {pos}/cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,15,12,.55) 0%,rgba(20,15,12,0) 26%,rgba(20,15,12,0) 42%,rgba(20,15,12,.86) 74%,rgba(20,15,12,.95) 100%)}}
</style>
<div class="page" style="color:#F6EFE3;justify-content:space-between">
 <div class="bgp"></div><div class="shade"></div>
 <div style="position:relative">{LOGO}</div>
 <div style="position:relative">
  <div class="h1" style="font-size:{S[0]}px;{style}">{q}</div>
  <div style="font-size:{S[1]}px;margin-top:26px;line-height:1.3;font-weight:700;color:#E8D6B5">{line}</div>
 </div>
</div>"""

def grid(fmt):
    items = [("p10091.png", "Szynka glazurowana"), ("p10087.png", "Kaczka konfitowana"),
             ("p10114.png", "Pastrami z jelenia"), ("p10090.jpg", "Półgęsek")]
    S = {"9x16": (100, 38), "4x5": (84, 34), "1x1": (70, 34)}[fmt]
    cells = "".join(f'<div class="cell"><div class="im" style="background-image:url(assets/{i})"></div><div class="nm">{n}</div></div>' for i, n in items)
    return f"""<style>
.grid{{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:22px;margin-top:30px}}
.cell{{background:#fff;border-radius:20px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 10px 26px rgba(30,26,23,.12)}}
.im{{flex:1;min-height:0;background-size:cover;background-position:center 60%}}
.nm{{font-weight:700;font-size:{S[1]}px;padding:14px 20px;line-height:1.1}}
</style>
<div class="page" style="background:linear-gradient(#F6EFE3,#EFE4D2)">
 {LOGO}
 <div class="h1" style="font-size:{S[0]}px;margin-top:24px">Tradycyjny smak<br>na <i style="color:#7A1F2B">tradycyjne święta</i></div>
 <div class="grid">{cells}</div>
</div>"""

def gift(fmt):
    S = {"9x16": (104, 40, 62), "4x5": (88, 36, 56), "1x1": (72, 34, 48)}[fmt]
    w = {"9x16": "100%", "4x5": "74%", "1x1": "54%"}[fmt]
    return f"""<style>
.ph{{position:relative;width:{w};aspect-ratio:1/1;align-self:center;border-radius:26px;margin-top:34px;background:url(assets/p6713.png) center/cover;box-shadow:0 18px 40px rgba(0,0,0,.4)}}
.tag{{position:absolute;left:50%;bottom:-36px;transform:translateX(-50%) rotate(-4deg);white-space:nowrap;background:#E8D6B5;color:#3a2a1c;font-family:CV;font-weight:700;font-size:{S[2]}px;
  padding:16px 38px 16px 60px;border-radius:10px;box-shadow:0 10px 24px rgba(0,0,0,.3);line-height:1}}
.tag:before{{content:"";position:absolute;left:22px;top:50%;width:20px;height:20px;margin-top:-10px;border-radius:50%;background:#1E1A17;box-shadow:inset 0 0 0 3px #b99a6a}}
</style>
<div class="page" style="background:radial-gradient(120% 70% at 50% 0%,#3a2f28 0%,#1E1A17 70%);color:#F6EFE3">
 {LOGO}
 <div class="h1" style="font-size:{S[0]}px;margin-top:24px">Wyślij bliskim<br><i style="color:#C9A24A">święta w paczce</i></div>
 <div class="ph"><div class="tag">Dla Mamy i Taty ♥</div></div>
 <div style="font-size:{S[1]}px;font-weight:700;line-height:1.3;margin-top:auto;padding-top:60px;color:#E8D6B5">Podaj ich adres przy zamówieniu.<br>Wyślemy schłodzone wędliny.</div>
</div>"""

DESIGNS = {
 "A_wigilia_obiad": lambda f: offer(f, False, "Cała Wigilia<br>i świąteczny obiad",
     ("p10140.jpg", "center 60%", "cover", "Zestaw wigilijny", "7 wyrobów na Wigilię", 195, 17),
     ("p10087.png", "70% 75%", "135%", "Świąteczny obiad", "9 wyrobów, tylko podgrzać", 283, 30)),
 "B_stol_prezent": lambda f: offer(f, True, "Na świąteczny stół<br>i pod choinkę",
     ("p5937.png", "center 70%", "cover", "Stół rodzinny", "6 ulubionych wędlin", 223, 24),
     ("p10114.png", "center 60%", "cover", "Leśny podarunek", "dziczyzna na prezent", 207, 22)),
 # 3.12: jasny motyw (jak A), poza tym identyczna z B – test jasny vs ciemny
 "B_stol_prezent_jasny": lambda f: offer(f, False, "Na świąteczny stół<br>i pod choinkę",
     ("p5937.png", "center 70%", "cover", "Stół rodzinny", "6 ulubionych wędlin", 223, 24),
     ("p10114.png", "center 60%", "cover", "Leśny podarunek", "dziczyzna na prezent", 207, 22)),
 "C_cytat_szynka": lambda f: hero(f, "u_szynka.jpg", {"9x16":"62% 50%","4x5":"55% 50%","1x1":"55% 50%"}[f],
     "Nie wyobrażam sobie świąt bez dobrej wędliny", "Świąteczne wędliny z manufaktury", quote=True),
 "D_dzielic_sie": lambda f: hero(f, "p10091.png", "center 40%",
     'Dla tych, którzy lubią dzielić się <i style="color:#E0B65A">dobrym smakiem</i>', "Szynka glazurowana ze skórą · na świąteczny stół"),
 "E_tradycyjny_smak": grid,
 "F_wyslij_bliskim": gift,
}

def html(name, fmt):
    w, h = FMT[fmt]; st, sb = SAFE[fmt]
    return f"""<!doctype html><html><head><meta charset=utf-8><style>:root{{--w:{w}px;--h:{h}px;--st:{st}px;--sb:{sb}px}}{BASE}</style></head>
<body>{DESIGNS[name](fmt)}</body></html>"""

if __name__ == "__main__":
    names = sys.argv[1:] or list(DESIGNS)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for n in names:
            for fmt, (w, h) in FMT.items():
                f = D / f"_{n}_{fmt}.html"; f.write_text(html(n, fmt), encoding="utf-8")
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(300)
                pg.screenshot(path=str(OUT / f"PW_S1_{n}_{fmt}.png"))
                pg.close()
        b.close()
    print("ok")
