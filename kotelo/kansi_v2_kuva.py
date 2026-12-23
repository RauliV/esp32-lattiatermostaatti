"""Kotelo v2:n kansi edestä katsottuna: OLED-moduulin, piikkiriman, lasin, ikkunan ja käyttöpaneelin paikat.
Mitat luetaan kotelo_v2.py:stä (ajaa sen). PNG Chromella ../kaaviot-kansioon.
"""
import os, runpy, subprocess, contextlib, io

HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    K = runpy.run_path(os.path.join(HERE, "kotelo_v2.py"))
MEDIA = os.path.join(HERE, "..", "kaaviot")
W_, IL, IW = K["WALL"], K["IL"], K["IW"]
k = 7.0
OX, OY = 40, 110


def X(x): return OX + (x + W_) * k
def Y(y): return OY + (IW + W_ - y) * k


el = []
def add(s): el.append(s)
def rect(x0, y0, x1, y1, fill="none", stroke="#333", sw=1.5, dash=None, op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*k:.1f}" height="{(y1-y0)*k:.1f}" fill="{fill}" '
        f'fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def circ(x, y, d, fill="none", stroke="#333", sw=1.5, dash=None):
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{d/2*k:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dd}/>')
def text(x, y, s, size=13, anchor="middle", col="#222", bold=False, raw=False):
    px, py = (x, y) if raw else (X(x), Y(y))
    fw = ' font-weight="bold"' if bold else ""
    add(f'<text x="{px:.1f}" y="{py:.1f}" font-family="Helvetica, Arial" font-size="{size}" text-anchor="{anchor}" '
        f'fill="{col}"{fw}>{s}</text>')
def dim_h(x0, x1, y, label, off=0):
    a, b, yy = X(x0), X(x1), Y(y) + off
    add(f'<line x1="{a}" y1="{yy}" x2="{b}" y2="{yy}" stroke="#c0392b" stroke-width="1.2" marker-start="url(#m)" marker-end="url(#m)"/>')
    text((a + b) / 2, yy - 5, label, 12, col="#c0392b", raw=True)
def dim_v(x, y0, y1, label, off=0):
    xx, a, b = X(x) + off, Y(y0), Y(y1)
    add(f'<line x1="{xx}" y1="{a}" x2="{xx}" y2="{b}" stroke="#c0392b" stroke-width="1.2" marker-start="url(#m)" marker-end="url(#m)"/>')
    add(f'<text x="{xx + 6}" y="{(a + b) / 2 + 4}" font-family="Helvetica" font-size="12" fill="#c0392b">{label}</text>')


# kansi ulkoreunat ja väliseinä
rect(-W_, -W_, IL + W_, IW + W_, fill="#eceae4", sw=2)
dy = K["DIV_Y"] + W_ / 2
add(f'<line x1="{X(0)}" y1="{Y(dy)}" x2="{X(IL)}" y2="{Y(dy)}" stroke="#999" stroke-dasharray="6 4"/>')
hy = (K["DIV_Y"] + W_ + IW) / 2
text(IL / 2, hy, "230 V -lokero", 16, col="#a33")
text(IL / 2, hy - 6, "(rele)", 13, col="#a33")

# OLED-moduuli (kannen takana, katkoviiva)
cx, y0 = K["OL_CX"], K["OL_Y0"]
L, Wd = K["OL_L"], K["OL_W"]
rect(cx - L/2, y0, cx + L/2, y0 + Wd, fill="#2f5fb3", stroke="#1d3f7a", sw=1.5, dash="5 3", op=0.18)
gl = K["OL_GLASS_L"]
rect(cx - gl/2, y0 + K["OL_VIS_Y0"], cx + gl/2, y0 + K["OL_GLASS_Y1"], fill="#111", stroke="#111", sw=1, op=0.12, dash="3 3")
rect(cx - gl/2, y0 + K["OL_VIS_Y0"], cx + gl/2, y0 + K["OL_VIS_Y0"] + K["OL_VIS_H"], stroke="#111", sw=1.2, dash="3 3")
# piikkirima (4 nastaa) moduulin alareunassa
for i in range(4):
    px = cx - 3.81 + i * 2.54
    rect(px - 1.2, y0 + 0.07, px + 1.2, y0 + 2.47, fill="#222", stroke="#222", sw=0.5, op=0.85)
# nastojen nimet edestä katsottuna: vasemmalta SDA SCK GND VDD (päätelty etupuolen kuvasta)
for i, n in enumerate(["SDA", "SCK", "GND", "VDD"]):
    text(cx - 3.81 + i * 2.54, y0 - (2.6 if i % 2 == 0 else 5.0), n, 10, col="#1d3f7a", bold=True)
text(cx + L/2 + 2, y0 + 0.6, "◄ piikkirima (4 nastaa, osoittavat koteloon päin)", 12, "start", "#1d3f7a")
# ruuvitornit
for (x, y) in K["OL_HOLES"]:
    far = y > y0 + Wd / 2
    circ(x, y, 4.4 if far else 5.5, fill="#bbb", stroke="#666")
    circ(x, y, 2.1, fill="#fff", stroke="#666", sw=1)
# ikkuna (läpi) + ulkoviiste
wl, ww, wcy = K["OL_WIN_L"], K["OL_WIN_W"], K["OL_WIN_CY"]
rect(cx - wl/2 - 1.6, wcy - ww/2 - 1.6, cx + wl/2 + 1.6, wcy + ww/2 + 1.6, fill="#d6d3cb", stroke="#777", sw=1)
rect(cx - wl/2, wcy - ww/2, cx + wl/2, wcy + ww/2, fill="#0a0d12", stroke="#000", sw=1.5)
text(cx, wcy + 1.5, "24.7°C", 30, col="#bfe9ff", bold=True)
text(cx, wcy - 5.5, "ikkuna 31,4 × 16,4", 11, col="#9ab")

# käyttöpaneeli (takana) + napit + LEDit
pcx, pcy, pl, pw = K["PN_CX"], K["PN_CY"], K["PN_L"], K["PN_W"]
rect(pcx - pl/2, pcy - pw/2, pcx + pl/2, pcy + pw/2, fill="#3a7d44", stroke="#2c5f2d", dash="5 3", op=0.15)
for (dx, dy) in K["PN_HOLES"]:
    circ(pcx + dx, pcy + dy, 5.5, fill="#bbb", stroke="#666")
for bx, nm in zip(K["BTN_X"], ["◄", "▼", "▲", "○"]):
    circ(pcx + bx, pcy, K["BTN_D"], fill="#fff", stroke="#333", sw=1.5)
    text(pcx + bx, pcy + 6.0, nm, 14, col="#333")
for lx, colr in zip(K["LED_X"], ["#1e8449", "#c0392b"]):
    circ(pcx + lx, pcy, K["LED_D"], fill=colr, stroke="#333", sw=1)
text(pcx, pcy - pw/2 - 2.8 + 0.0, "", 1)

# mitat
dim_h(-W_, cx, -W_, f"{cx + W_:.1f} (ikkunan ja nappirivin keskilinja ulkoreunasta)".replace(".", ","), off=34)
dim_v(IL + W_, -W_, wcy, f"{wcy + W_:.1f} ikkunan keskelle".replace(".", ","), off=120)
dim_v(IL + W_, -W_, pcy, f"{pcy + W_:.1f} nappien keskelle".replace(".", ","), off=240)
dim_h(cx - L/2, cx + L/2, y0 + Wd, "moduuli 35,7", off=-18)
dim_v(cx + L/2, y0, y0 + Wd, "33,7", off=10)

leg_x = X(IL + W_) + 400
lines = [("Kansi edestä katsottuna (seinään asennettuna)", True),
         ("Katkoviivat = kannen takana", False), ("", False),
         ("Sininen = OLED-moduuli 35,7 × 33,7", False),
         ("  • piikkirima ALAREUNASSA, nappien puolella;", False),
         ("    nastat vasemmalta SDA SCK GND VDD", False),
         ("  • lasi alkaa 6 mm riman reunasta", False),
         ("  • näkyvä lasi 34,45 × 18,25 (yhtenäinen kehys)", False),
         ("  • lasin alaosa (ohjainpiiri) riman vastakkaisella", False),
         ("    puolella, ylhäällä – arvio, tarkista", False),
         ("  • 4 ruuvitornia M2,5, korkeus 2,15 – arvio", False),
         ("    (lasin pinta → piirilevyn etupinta)", False), ("", False),
         ("Vihreä = nappipaneeli 70 × 30,18 (3 × 7 cm levy kokonaisena, M1,7)", False),
         ("  ◄ TAKAISIN  ▼ ALAS  ▲ YLÖS  ○ OK", False),
         ("  LEDit: vihreä vasen, punainen oikea", False), ("", False),
         ("Tekstin suunta käännetään ohjelmasta", False),
         ("(rotation 0/180), jos näyttö on ylösalaisin.", False)]
for i, (t, b) in enumerate(lines):
    text(leg_x, 140 + i * 21, t, 14 if b else 13, "start", "#222", b, raw=True)

Wc, Hc = int(leg_x + 400), int(Y(-W_) + 90)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wc}" height="{Hc}" viewBox="0 0 {Wc} {Hc}">'
       '<defs><marker id="m" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
       '<path d="M0,0 L10,5 L0,10 z" fill="#c0392b"/></marker></defs>'
       f'<rect width="{Wc}" height="{Hc}" fill="#fff"/>'
       '<text x="30" y="40" font-family="Helvetica" font-size="22" font-weight="bold">ESP32-lattiatermostaatti v2 – kansi edestä: '
       '1,3" OLED ja nappipaneeli</text>'
       '<text x="30" y="66" font-family="Helvetica" font-size="13" fill="#555">Mitat mm, kotelon ulkoreunoista. '
       'OLEDin mitat mitattu 18.12.2026; merkityt arviot tarkistetaan ennen tulostusta.</text>'
       + "".join(el) + "</svg>")
svgp = os.path.join(MEDIA, "termostaatti_kotelo_v2_kansi_edesta.svg")
png = svgp[:-4] + ".png"
open(svgp, "w").write(svg)
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={Wc},{Hc}",
                f"--screenshot={png}", "file://" + svgp], check=True, capture_output=True, timeout=60)
print(png)
