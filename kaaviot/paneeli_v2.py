"""ESP32-lattiatermostaatti v2: nappipaneeli 3 × 7 cm reikälevystä kokonaisena (24 × 10 reikää, PY-3cm×7cm).
Levyn omat merkinnät: kirjaimet A–X pituussuunnassa, numerot 01–10 poikittain. Kiinnitys levyn omista Ø2-kulmarei'istä (65,9 × 26,11 mm).
Komponenttipuoli = kanteen päin (edestä katsottuna), juotospuoli peilattuna. PNG Chromella tähän kansioon.
Napit 6×6 THT: jalat 6,5 × 4,5 mm → reikäväli 3 riviä × 2 saraketta (7,62 × 5,08), jalkoja hieman taivutetaan.
Kytkentä vastakkaisiin kulmajalkoihin (ylävasen = signaali, alaoikea = GND), joten painikkeen kääntö ei haittaa.
"""
import os, subprocess

COLS, ROWS = 24, 10
LET = "ABCDEFGHIJKLMNOPQRSTUVWX"
def nm(c, r): return f"{LET[c - 1]}{r:02d}"
P = 26                      # px / reikäväli
OUT = os.path.dirname(os.path.abspath(__file__))
C = {"GND": "#222", "TAKAISIN": "#ffd60a", "OK": "#ffffff", "ALAS": "#ff8c1a", "YLÖS": "#1746ff", "LEDG": "#1e8449", "LEDR": "#e74c3c"}
BTN = [(5, "TAKAISIN", "◄"), (10, "ALAS", "▼"), (15, "YLÖS", "▲"), (20, "OK", "○")]   # keskisarake (1-pohj.)
TRACES = [("GND", [(2, 9), (23, 9)]), ("GND", [(2, 6), (2, 9)]), ("GND", [(23, 6), (23, 9)]),
          ("GND", [(12, 9), (12, 10)])]
for c, nimi, _ in BTN:
    TRACES.append(("GND", [(c + 1, 7), (c + 1, 9)]))
    TRACES.append((nimi, [(c - 1, 4), (c - 1, 1)]))
TRACES += [("LEDG", [(2, 5), (2, 1)]), ("LEDR", [(23, 5), (23, 1)])]
WIRES = [(2, 1, "J5 VIH", "LEDG"), (4, 1, "J3 TAKAISIN", "TAKAISIN"), (9, 1, "J3 ALAS", "ALAS"), (14, 1, "J3 YLÖS", "YLÖS"),
         (19, 1, "J3 OK", "OK"), (23, 1, "J5 PUN", "LEDR"), (12, 10, "J3 GND (+ J5 GND)", "GND")]

# tarkistus: eri verkot eivät jaa reikää
occ = {}
def mark(c, r, n):
    if occ.get((c, r), n) != n:
        raise SystemExit(f"ristiriita {c},{r}: {occ[(c, r)]} / {n}")
    occ[(c, r)] = n
for n, pts in TRACES:
    for (c0, r0), (c1, r1) in zip(pts, pts[1:]):
        for i in range(max(abs(c1 - c0), abs(r1 - r0)) + 1):
            mark(c0 + (i if c1 > c0 else -i if c1 < c0 else 0), r0 + (i if r1 > r0 else -i if r1 < r0 else 0), n)
for c, _, _ in BTN:
    for (cc, rr) in [(c - 1, 7), (c + 1, 4)]:       # käyttämättömät jalat
        mark(cc, rr, f"nappi{c}-vapaa")

el = []
def add(s): el.append(s)
def txt(x, y, s, size=12, anchor="middle", col="#222", bold=False):
    b = ' font-weight="bold"' if bold else ""
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Helvetica, Arial" font-size="{size}" text-anchor="{anchor}" fill="{col}"{b}>{s}</text>')


def board(ox, oy, mirror, title):
    M = (70.0 - 23 * 2.54) / 2 / 2.54          # päätymarginaali reikävälinä (70 mm levy)
    MY = (30.18 - 9 * 2.54) / 2 / 2.54         # sivumarginaali (30,18 mm levy)
    W, H = (23 + 2 * M) * P, (9 + 2 * MY) * P
    add(f'<rect x="{ox}" y="{oy}" width="{W:.0f}" height="{H:.0f}" rx="6" fill="#2a63b5" stroke="#163a6b" stroke-width="2"/>')
    txt(ox + W / 2, oy - (78 if mirror else 30), title, 15, bold=True, col="#1b4f8a")
    def xy(c, r):
        cc = (COLS + 1 - c) if mirror else c
        return ox + (M + cc - 1) * P, oy + (MY + r - 1) * P
    for c in range(1, COLS + 1):
        x, _ = xy(c, 1); txt(x, oy - 8, LET[c - 1], 10, col="#333")
    for r in range(1, ROWS + 1):
        _, y = xy(1, r); txt(ox - 12, y + 4, f"{r:02d}", 10, col="#333")
        for c in range(1, COLS + 1):
            x, _ = xy(c, r)
            add(f'<circle cx="{x}" cy="{y}" r="5" fill="#e8c35a" stroke="#9a7b1f"/><circle cx="{x}" cy="{y}" r="2" fill="#1d3557"/>')
    # levyn omat kiinnitysreiät Ø2: 65,9 × 26,11 mm keskiöstä keskiöön
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = ox + W / 2 + sx * 32.95 / 2.54 * P
            cy = oy + H / 2 + sy * 13.055 / 2.54 * P
            add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{1.0/2.54*P:.1f}" fill="#fff" stroke="#c0392b" stroke-width="2"/>')
    if not mirror:
        for c, name, sym in BTN:
            x0, y0 = xy(c - 1, 4); x1, y1 = xy(c + 1, 7)
            add(f'<rect x="{x0 - 10}" y="{y0 - 10}" width="{x1 - x0 + 20}" height="{y1 - y0 + 20}" rx="3" fill="#333" fill-opacity="0.85" stroke="#000"/>')
            add(f'<circle cx="{(x0 + x1) / 2}" cy="{(y0 + y1) / 2}" r="{1.75/2.54*P*2:.1f}" fill="#555" stroke="#111"/>')
            txt((x0 + x1) / 2, (y0 + y1) / 2 + 5, sym, 14, col="#fff")
            txt((x0 + x1) / 2, y1 + 34, name, 11, bold=True, col="#fff")
            for (cc, rr) in [(c - 1, 4), (c + 1, 4), (c - 1, 7), (c + 1, 7)]:
                x, y = xy(cc, rr); add(f'<circle cx="{x}" cy="{y}" r="4" fill="#ccc" stroke="#000"/>')
        for c, col, lab in [(2, C["LEDG"], "vihreä"), (23, C["LEDR"], "pun.")]:
            x, ya = xy(c, 5); _, yk = xy(c, 6)
            add(f'<circle cx="{x}" cy="{(ya + yk) / 2}" r="{1.5/2.54*P:.1f}" fill="{col}" stroke="#000" stroke-width="1.5"/>')
            txt(x + (16 if c < 12 else -16), ya + 2, "+", 13, col="#fff", bold=True)
            txt(x, yk + 46, lab, 11, col="#fff", bold=True)
    else:
        for n, pts in TRACES:
            d = " ".join(f"{xy(c, r)[0]},{xy(c, r)[1]}" for c, r in pts)
            add(f'<polyline points="{d}" fill="none" stroke="#111" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>')
            add(f'<polyline points="{d}" fill="none" stroke="{C[n]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        for c, r, lab, n in WIRES:
            x, y = xy(c, r)
            add(f'<circle cx="{x}" cy="{y}" r="7" fill="#fff" stroke="{C[n]}" stroke-width="3"/>')
            ty = oy - 46 if r == 1 else oy + H + 24
            add(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{ty + (8 if r == 1 else -14)}" stroke="{C[n]}" stroke-width="1.5" stroke-dasharray="3 2"/>')
            txt(x, ty, lab, 10, col="#222", bold=True); txt(x, ty + (-13 if r == 1 else 13), nm(c, r), 10, col="#555")
        for c, _, _ in BTN:
            for (cc, rr, k) in [(c - 1, 4, "S"), (c + 1, 7, "G")]:
                x, y = xy(cc, rr); add(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" fill="none" stroke="#fff" stroke-width="1.5"/>')
        for c in (2, 23):
            x, y = xy(c, 5); txt(x + (14 if c > 12 else -14) * -1, y + 4, "+", 13, col="#fff", bold=True)
    return W, H


W, H = board(60, 130, False, "KOMPONENTTIPUOLI (kanteen päin, edestä katsottuna)")
board(60, 130 + H + 190, True, "JUOTOSPUOLI (peilattu, johdot takaa)")
notes = ["Levy kokonaisena, ei leikata. Kiinnitys levyn omista Ø2-kulmarei'istä kannen torneihin: 4 × M1,7×6 uppokanta.",
         "Komponenttipuoli = puoli, jolta katsottuna A on vasemmalla ja 01 ylhäällä. Jos merkinnät ovat vain toisella puolella, merkitse A01-kulma tussilla.",
         "Napit 6×6×5 mm riveille 04 ja 07: TAKAISIN D–F, ALAS I–K, YLÖS N–P, OK S–U. Jalat taivutetaan 3 × 2 reiän ruutuun.",
         "Kytkentä vastakkaisiin kulmajalkoihin (S = signaali ylävasen rivi 04, G = GND alaoikea rivi 07): toimii kumminkin päin painike on.",
         "LEDit: vihreä B, punainen W. Pitkä jalka (+) riville 05, lyhyt 06. Kärjen korkeus 10,4 mm levyn pinnasta = kannen ulkopinnan tasalla.",
         "Johtojen värit (vahvistettu 21.12.): TAKAISIN keltainen, ALAS oranssi, YLÖS sininen, OK valkoinen, VIH vihreä, PUN punainen, GND harmaa.",
         "GND-kisko rivillä 09 (B–W). Johdot (7 kpl) tuodaan juotospuolelta: signaalit rivillä 01, GND L10. Muut reiät tyhjiä."]
for i, t in enumerate(notes):
    txt(60, 130 + 2 * H + 260 + i * 20, t, 13, "start", "#333")
Wc, Hc = int(max(W + 120, 1150)), int(130 + 2 * H + 260 + len(notes) * 20 + 30)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wc}" height="{Hc}" viewBox="0 0 {Wc} {Hc}"><rect width="{Wc}" height="{Hc}" fill="#fff"/>'
       '<text x="30" y="40" font-family="Helvetica" font-size="22" font-weight="bold">ESP32-lattiatermostaatti v2 – nappipaneeli</text>'
       '<text x="30" y="64" font-family="Helvetica" font-size="13" fill="#555">Reikäjako 2,54 mm. Sarakkeet A–X vasemmalta edestä katsottuna, '
       'rivit 01–10 ylhäältä (levyn omat merkinnät). Paikat sopivat kannen v2 nappi- ja LED-reikiin (päivitetty 18.12.2026).</text>'
       + "".join(el) + "</svg>")
svgp = os.path.join(OUT, "ESP32_termostaatti_v2_paneeli.svg"); png = svgp[:-4] + ".png"
open(svgp, "w").write(svg)
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                "--hide-scrollbars", f"--window-size={Wc},{Hc}", f"--screenshot={png}", "file://" + svgp],
               check=True, capture_output=True, timeout=60)
print(png)
