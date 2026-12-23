"""ESP32-lattiatermostaatti v2: kytkentäkaavio ja reikälevyn havainnekuva (18.12.2026).

Tuottaa tähän kansioon:
  ESP32_termostaatti_v2_kytkenta.svg   – periaatekaavio
  ESP32_termostaatti_v2_reikalevy.svg  – 7×9 cm reikälevy (24×30 reikää), komponenttipuoli + juotospuoli peilattuna
PNG:t tehdään Chromella (render_png).

Mitattu kuvasta 18.12.: reikälevy 7×9 cm = 26 × 31 reikää (90 mm:n sivulla 31, painetut kirjaimet A–Z + A–E),
ESP32 NodeMCU ESP-32S V1.1: pinnirivien väli 22,86 mm = 9 reikää (8 tyhjää väliin).
Jos rivien väli on 22,9 mm (9 reikää), oikea rivi ja sen johtimet siirtyvät yhden sarakkeen vasemmalle.
"""
import os, subprocess

OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "Helvetica, Arial"

# ---------- värit (johtimen merkitys) ----------
C = {
    "5V": "#d35400", "GND": "#222222", "3V3": "#c0392b", "34": "#8e44ad", "25": "#2471a3",
    "TAK": "#ffd60a", "OK": "#ffffff", "ALAS": "#ff8c1a", "YLOS": "#1746ff", "SDA": "#b7950b", "SCL": "#7d6608", "LEDG": "#1e8449", "LEDR": "#e74c3c",
    "HAN": "#d63384", "HAN5V": "#e67e22",
}


class Svg:
    def __init__(s, w, h):
        s.w, s.h, s.o = w, h, []

    def add(s, t):
        s.o.append(t)

    def rect(s, x, y, w, h, fill="none", stroke="#333", sw=1.5, rx=0, dash=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
              f'stroke="{stroke}" stroke-width="{sw}" opacity="{op}"{d}/>')

    def line(s, pts, col="#333", sw=2, dash=None, op=1, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        s.add(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" '
              f'stroke-linecap="{cap}" opacity="{op}"{d}/>')

    def circ(s, x, y, r, fill="#fff", stroke="#333", sw=1.5):
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(s, x, y, t, size=14, anchor="start", col="#222", bold=False, italic=False):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        fw = ' font-weight="bold"' if bold else ""
        fs = ' font-style="italic"' if italic else ""
        if col == "#fff":
            fw += ' stroke="#17375f" stroke-width="3" paint-order="stroke" stroke-linejoin="round"'
        s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{col}" '
              f'text-anchor="{anchor}"{fw}{fs}>{t}</text>')

    def save(s, path):
        with open(path, "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" '
                    f'viewBox="0 0 {s.w} {s.h}"><rect width="{s.w}" height="{s.h}" fill="#fff"/>')
            f.write("".join(s.o))
            f.write("</svg>")


# =====================================================================
# 1) Reikälevy
# =====================================================================
# 20.12.2026: LEFT/RIGHT ovat ESP:n POHJASTA katsottuna (kuva 17.12.). Kannassa ESP on moduuli ylöspäin,
# joten levy käännetään: osat tulevat sille puolelle, jota 18.12. kuvassa kutsuttiin juotospuoleksi. Koordinaatit
# (sarake, rivi) ja johdinreitit pysyvät samoina; komponenttipuolelta katsottuna sarake 1 on OIKEALLA.
FLIP = True
COLS, ROWS = 26, 31
RL = [chr(65 + i) for i in range(26)] + [chr(65 + i) + "'" for i in range(5)]   # rivikirjaimet
LX, RX = 7, 16                     # ESP32:n pinnirivit
PIN_R0 = 2                         # ensimmäinen pinni (USB-pää ylhäällä)
LEFT = ["5V", "CMD", "SD3", "SD2", "13", "GND", "12", "14", "27", "26", "25", "33", "32", "35", "34",
        "VN", "VP", "EN", "3V3"]
RIGHT = ["CLK", "SD0", "SD1", "15", "2", "0", "4", "16", "17", "5", "18", "19", "GND", "21", "RX", "TX",
         "22", "23", "GND"]


def lp(name):
    return (LX, PIN_R0 + LEFT.index(name))


def rp(name, nth=0):
    idx = [i for i, n in enumerate(RIGHT) if n == name][nth]
    return (RX, PIN_R0 + idx)


# Juotospuolen johtimet: (verkko, [(sarake, rivi), ...]) – suorat pätkät, ei risteyksiä.
BTN_NETS = ("TAK", "OK", "ALAS", "YLOS")
TRACES = [
    ("3V3", [(6, 0), (25, 0)]),                                     # OLED:n 3V3 yläreunaa pitkin
    ("3V3", [lp("3V3"), (6, 20)]),                                  # hyppylangan alkupää
    ("5V", [lp("5V"), (0, 2), (0, 27), (1, 27)]),                   # releelle vasenta reunaa pitkin
    ("GND", [rp("GND", 0), (17, 14), (17, 1), (25, 1)]),            # OLED GND
    ("SDA", [rp("21"), (19, 15), (19, 2), (25, 2)]),
    ("SCL", [rp("22"), (20, 18), (20, 3), (25, 3)]),
    ("TAK", [lp("13"), (1, 6), (1, 9)]),                    # TAKAISIN
    ("OK", [lp("27"), (1, 10)]),                                   # OK
    ("ALAS", [lp("33"), (5, 13), (5, 11), (1, 11)]),                 # ALAS
    ("YLOS", [lp("32"), (3, 14), (3, 12), (1, 12)]),                 # YLÖS
    ("GND", [(1, 13), (2, 13), (2, 29)]),                           # nappien GND -> kisko
    ("GND", [(2, 29), (16, 29)]),                                   # GND-kisko alareunassa
    ("GND", [(3, 27), (3, 29)]),                                    # rele DC-
    ("GND", [rp("GND", 1), (16, 29)]),                              # ESP GND -> kisko (+ LED GND)
    ("GND", [(8, 22), (8, 29)]),                                    # anturisolmun maa
    ("25", [lp("25"), (11, 12), (11, 24)]),
    ("25", [(5, 24), (5, 27)]),
    ("34", [lp("34"), (9, 16), (9, 27)]),
    ("3V3", [lp("3V3"), (7, 27)]),
    ("LEDG", [rp("16"), (14, 9), (14, 21)]),
    ("LEDG", [(14, 25), (14, 27)]),
    ("LEDR", [rp("17"), (15, 10), (15, 21)]),
    ("LEDR", [(15, 25), (15, 27)]),
    # HAN-lukija (valinnainen, mittarin viereen tulevaa laitetta varten): GPIO23 = UART RX, R4 10 k ylösveto 3V3:een
    ("HAN", [rp("23"), (21, 19), (21, 8), (25, 8)]),
    ("HAN", [(21, 4), (21, 8)]),                                     # R4:n alapää datalinjaan
    # JA–KA-siltaa (HAN +5 V → DREQ) ei tehty 21.12.: kaapeli 6P4C, nasta 1 puuttuu
    ("GND", [(16, 29), (24, 29), (24, 11), (25, 11)]),               # HAN GND kiskosta
]
# Eristetty hyppylanka komponenttipuolella (ainoa risteävä yhteys)
JUMPERS = [("25", (11, 24), (5, 24)), ("3V3", (6, 20), (6, 0))]

# Komponentit: (tunnus, arvo, [(c, r), ...], tyyppi)
PARTS = [
    ("R1", "47 kΩ", [(9, 22), (8, 22)], "R_stand"),
    ("C1", "100 nF", [(9, 23), (8, 23)], "C"),      # 20.12.: rivi Y → X (YU–YO-hyppylanka makaa rivillä Y suorana)
    ("C2", "10 µF", [(9, 26), (8, 26)], "E"),       # + = GPIO34 (sarake 9), − = GND (sarake 8)
    ("R2", "1 kΩ", [(14, 21), (14, 25)], "R"),
    ("R3", "1 kΩ", [(15, 21), (15, 25)], "R"),
    ("R4", "10 kΩ", [(21, 0), (21, 4)], "R"),       # HAN-datan ylösveto 3V3 (rivi A) → GPIO23
]
# Liittimet: (tunnus, nimi, tyyppi, [(c, r, pinnin nimi)], tekstin paikka)
STRIP16 = (1, 16)   # sarakeindeksit 0-pohjaisina: B'Y … B'J

CONNS = [
    ("J1", "Rele", "hdr16", [(1, 27, "DC+"), (3, 27, "DC−"), (5, 27, "IN1")], "below"),
    ("J2", "Anturi", "hdr16", [(7, 27, "NTC"), (9, 27, "NTC")], "below"),
    ("J3", "Napit", "hdr", [(1, 9, "TAKAISIN"), (1, 10, "OK"), (1, 11, "ALAS"), (1, 12, "YLÖS"),
                           (1, 13, "GND")], "left"),
    ("J4", "OLED (I²C)", "xh", [(25, 0, "3V3"), (25, 1, "GND"), (25, 2, "SDA"), (25, 3, "SCL")], "right"),
    ("J5", "LEDit", "hdr16", [(14, 27, "VIH"), (15, 27, "PUN"), (16, 27, "GND")], "below"),
    ("J6", "HAN", "xh", [(25, 8, "DATA"), (25, 9, "+5V"), (25, 10, "DREQ"), (25, 11, "GND")], "right"),
]


def check_layout():
    """Tarkistaa, ettei kaksi eri verkkoa käytä samaa reikää juotospuolella."""
    occ = {}

    def mark(c, r, net, why):
        if (c, r) in occ and occ[(c, r)][0] != net:
            raise SystemExit(f"Ristiriita reiässä {c},{r}: {occ[(c, r)]} vs {net} {why}")
        occ.setdefault((c, r), (net, why))

    for net, pts in TRACES:
        for (c0, r0), (c1, r1) in zip(pts, pts[1:]):
            assert c0 == c1 or r0 == r1, (net, pts)
            for i in range(max(abs(c1 - c0), abs(r1 - r0)) + 1):
                c = c0 + (i if c1 > c0 else -i if c1 < c0 else 0)
                r = r0 + (i if r1 > r0 else -i if r1 < r0 else 0)
                mark(c, r, net, "johdin")
    # ESP:n pinnit, joita ei käytetä, eivät saa olla johtimen alla
    used_l = {"5V", "13", "27", "33", "32", "25", "34", "3V3"}
    used_r = {"GND", "21", "22", "16", "17", "23"}
    for i, n in enumerate(LEFT):
        if n not in used_l:
            mark(LX, PIN_R0 + i, "ESP-" + n, "pinni")
    for i, n in enumerate(RIGHT):
        if n not in used_r:
            mark(RX, PIN_R0 + i, "ESP-" + n, "pinni")
    for c in range(COLS):
        for r in range(ROWS):
            pass
    return occ


def board_svg():
    check_layout()
    P = 22.0                      # piirron mittakaava px / 2,54 mm
    W = COLS * P + 2 * 30
    H = ROWS * P + 2 * 30
    s = Svg(int(2 * W + 3 * 170 + 40), int(H + 300))
    s.text(30, 36, "ESP32-lattiatermostaatti v2 – reikälevy 7 × 9 cm (26 × 31 reikää)", 22, bold=True)
    if FLIP:
        s.text(30, 60, "KÄÄNNETTY 20.12.: vasen = komponenttipuoli, ESP moduuli ylöspäin (sarake Z oikealla). "
                       "Oikea = juotospuoli (sarake Z vasemmalla). Keltaiset kirjaimet = levyyn painetut "
                       "sarakekirjaimet ylä- ja alareunassa. Paikat: rivi + sarake, esim. CS = ESP 5V.", 13,
               col="#b03a2e", bold=True)
    else:
        s.text(30, 60, "Vasen: komponenttipuoli (johtimet juotospuolella, kuvattu läpi). Oikea: juotospuoli peilattuna, "
                       "kuten levy näkyy käännettynä.", 14, col="#555")

    def panel(ox, oy, mirror, comp):
        def xy(c, r):
            cc = (COLS - 1 - c) if mirror else c
            return ox + 30 + cc * P + P / 2, oy + 30 + r * P + P / 2

        def inward(x):
            """+1 jos levyn keskikohta on pisteen oikealla puolella."""
            return 1 if x < ox + W / 2 else -1

        s.rect(ox, oy, W, H, fill="#2e6fb5" if comp else "#2a63a3", stroke="#1b4f8a", sw=2, rx=8)
        for c in range(COLS):
            for r in range(ROWS):
                x, y = xy(c, r)
                s.circ(x, y, 4.2, fill="#d9b44a", stroke="#a8862f", sw=1)
                s.circ(x, y, 1.6, fill="#1b2a3a", stroke="none", sw=0)
        # sarake- ja rivinumerot
        for c in range(0, COLS, 1):
            x, _ = xy(c, 0)
            if FLIP:   # levyyn painetut sarakekirjaimet (kuva 20.12.: A vasemmalla, kun ESP moduuli ylöspäin)
                s.text(x, oy + 20, chr(65 + COLS - 1 - c), 11, "middle", "#ffeb3b", True)
                s.text(x, oy + H - 8, chr(65 + COLS - 1 - c), 11, "middle", "#ffeb3b", True)   # 20.12.: myös alareunaan kirjaimet
            else:
                s.text(x, oy + 20, str(c + 1), 10, "middle", "#dde")
        for r in range(0, ROWS, 1):
            _, y = xy(0, r)
            s.text(ox + 12 if not mirror else ox + W - 12, y + 4, RL[r], 10, "middle", "#dde")
        # johtimet (komponenttipuolella himmeämpinä)
        for net, pts in TRACES:
            if comp:   # 20.12.: vaalea reunus, jotta tummat johtimet erottuvat sinisestä taustasta
                s.line([xy(*p) for p in pts], "#ffffff", 8, op=0.75)
            if net in BTN_NETS and not comp:
                s.line([xy(*p) for p in pts], "#111", 9)
            s.line([xy(*p) for p in pts], C[net], 4.5 if comp else 6, op=0.9 if comp else 1)
        if not comp:
            for cx, names in ((LX, LEFT), (RX, RIGHT)):
                for i, n in enumerate(names):
                    x, y = xy(cx, PIN_R0 + i)
                    s.rect(x - 6, y - 6, 12, 12, fill="none", stroke="#fff", sw=1.5)
                    if cx == LX and n in ("5V", "3V3", "13", "27", "33", "32", "25", "34") or \
                       cx == RX and n in ("GND", "21", "22", "16", "17", "23"):
                        d = inward(x)          # nimi ESP:n väliin
                        s.text(x + 12 * d, y + 4, n, 9, "start" if d > 0 else "end", "#fff", True)
            for ref, val, pads, kind in PARTS:
                for (c, r) in pads:
                    x, y = xy(c, r)
                    s.circ(x, y, 7, fill="none", stroke="#fff", sw=2)
                x, y = xy(*pads[0])
                s.text(x + 10, y - 8, ref, 10, "start", "#fff", True)
            for ref, name, kind, pins, where in CONNS:
                for c, r, pn in pins:
                    x, y = xy(c, r)
                    s.rect(x - 7, y - 7, 14, 14, fill="none", stroke="#ffeb3b", sw=2)
                c, r, _ = pins[0]
                x, y = xy(c, r)
                s.text(x, y - 10, ref, 11, "middle", "#ffeb3b", True)
            for net, a, b in JUMPERS:
                for p in (a, b):
                    x, y = xy(*p)
                    s.circ(x, y, 7, fill="none", stroke="#fff", sw=2)
                x, y = xy(*a)
                s.text(x, y + 20, "hyppylanka", 10, "middle", "#fff", True)
        if comp:
            # ESP32 ääriviiva + pinnirimat
            x0, y0 = xy(LX, PIN_R0)
            x1, y1 = xy(RX, PIN_R0 + 18)
            if x1 < x0:
                x0, x1 = x1, x0
            s.rect(x0 - P * 0.9, y0 - P * 1.9, (x1 - x0) + P * 1.8, (y1 - y0) + P * 3.0, fill="#111",
                   stroke="#555", sw=1.5, rx=4, op=0.33)
            s.rect((x0 + x1) / 2 - 28, y0 - P * 2.25, 56, 22, fill="#999", stroke="#555", rx=4)
            s.text((x0 + x1) / 2, y0 - P * 2.25 + 15, "USB-C", 11, "middle", "#111", bold=True)
            s.text((x0 + x1) / 2, (y0 + y1) / 2 - 10, "ESP32", 26, "middle", "#fff", bold=True)
            s.text((x0 + x1) / 2, (y0 + y1) / 2 + 14, "NodeMCU ESP-32S V1.1", 13, "middle", "#fff")
            s.text((x0 + x1) / 2, (y0 + y1) / 2 + 32, "naarasrimoissa", 13, "middle", "#fff")
            if FLIP:
                s.text((x0 + x1) / 2, (y0 + y1) / 2 + 52, "moduuli ylöspäin", 13, "middle", "#fff", True)
            for cx, names in ((LX, LEFT), (RX, RIGHT)):
                for i, n in enumerate(names):
                    x, y = xy(cx, PIN_R0 + i)
                    s.rect(x - P / 2 + 1, y - P / 2 + 1, P - 2, P - 2, fill="#222", stroke="#000", sw=1)
                    s.circ(x, y, 3, fill="#c9a640", stroke="none", sw=0)
                    d = inward(x)
                    s.text(x + 13 * d, y + 4, n, 10, "start" if d > 0 else "end", "#fff", bold=True)
            # komponentit
            for ref, val, pads, kind in PARTS:
                (xa, ya), (xb, yb) = xy(*pads[0]), xy(*pads[1])
                if kind == "R":
                    s.line([(xa, ya), (xb, yb)], "#bbb", 2)
                    cx, cy = (xa + xb) / 2, (ya + yb) / 2
                    s.rect(cx - 7, cy - 26, 14, 52, fill="#d8c3a0", stroke="#7a6", sw=1.2, rx=6)
                    left = ref == ("R3" if FLIP else "R2")   # 20.12.: käännetyssä kuvassa R3 on vasemmalla
                    s.text(cx + (-11 if left else 11), cy + 4, f"{ref}", 11,
                           "end" if left else "start", "#fff", bold=True)
                elif kind == "R_stand":
                    s.line([(xa, ya), (xb, yb)], "#bbb", 2)
                    s.circ(xa, ya, 8, fill="#d8c3a0", stroke="#7a6", sw=1.2)
                elif kind == "C":
                    s.line([(xa, ya), (xb, yb)], "#bbb", 2)
                    s.rect((xa + xb) / 2 - 9, ya - 7, 18, 14, fill="#e0a030", stroke="#8a5a10", sw=1.2, rx=6)
                elif kind == "E":
                    s.circ((xa + xb) / 2, ya, 11, fill="#1f3f8a", stroke="#0d1f45", sw=1.5)
                    s.text(xa + 8, ya - 10, "+", 13, "middle", "#fff", bold=True)
                if kind != "R":
                    s.text(xa + 14, ya + 4, f"{ref} {val}", 11, "start", "#fff", bold=True)
            # eristetty hyppylanka
            for net, a, b in JUMPERS:
                (xa, ya), (xb, yb) = xy(*a), xy(*b)
                s.line([(xa, ya), (xa - 10, ya - 14), (xb + 10, yb - 14), (xb, yb)], "#fff", 7)
                s.line([(xa, ya), (xa - 10, ya - 14), (xb + 10, yb - 14), (xb, yb)], C[net], 4)
                d = -inward(xb)          # selite ulospäin ESP:stä
                tx = xb + 14 * d
                s.text(tx, yb - 30 if b[1] > 0 else yb + 26, "eristetty", 10, "start" if d > 0 else "end",
                       "#fff", bold=True)
                s.text(tx, yb - 18 if b[1] > 0 else yb + 38, "hyppylanka", 10, "start" if d > 0 else "end",
                       "#fff", bold=True)
            # 20.12.: J1 + J2 + J5 yhtenä 16 paikan naarasrimana B'Y–B'J (sarakkeet 2–17), välipaikkojen jalat vedetty pois
            (sx0, sy0), (sx1, _) = xy(STRIP16[0], 27), xy(STRIP16[1], 27)
            s.rect(min(sx0, sx1) - P * 0.5, sy0 - P * 0.5, abs(sx1 - sx0) + P, P, fill="#151515", stroke="#000",
                   sw=1.5, rx=2)
            used = {c for _, _, k, pins, _ in CONNS if k == "hdr16" for c, _, _ in pins}
            for c in range(STRIP16[0], STRIP16[1] + 1):
                if c not in used:
                    x, y = xy(c, 27)
                    s.line([(x - 4, y - 4), (x + 4, y + 4)], "#777", 1.5)
                    s.line([(x - 4, y + 4), (x + 4, y - 4)], "#777", 1.5)
            # liittimet
            for ref, name, kind, pins, where in CONNS:
                pts = [xy(c, r) for c, r, _ in pins]
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                if kind == "screw":
                    s.rect(min(xs) - P * 0.9, min(ys) - P * 0.75, max(xs) - min(xs) + P * 1.8, P * 2.6,
                           fill="#2e9e5b", stroke="#145a32", sw=1.5, rx=3)
                    for (x, y) in pts:
                        s.circ(x, y + P * 0.95, 7, fill="#bbb", stroke="#555", sw=1.2)
                        s.line([(x - 5, y + P * 0.95 - 5), (x + 5, y + P * 0.95 + 5)], "#555", 2)
                elif kind == "hdr16":  # runko piirretty yllä (STRIP16)
                    pass
                elif kind == "hdr":   # musta naarasrima, välipaikat ilman jalkaa
                    s.rect(min(xs) - P * 0.5, min(ys) - P * 0.5, max(xs) - min(xs) + P, max(ys) - min(ys) + P,
                           fill="#151515", stroke="#000", sw=1.5, rx=2)
                else:
                    s.rect(min(xs) - P * 0.6, min(ys) - P * 0.6, max(xs) - min(xs) + P * 1.2,
                           max(ys) - min(ys) + P * 1.2, fill="#f4f1e8", stroke="#888", sw=1.5, rx=2)
                for (x, y), (_, _, pn) in zip(pts, pins):
                    s.circ(x, y, 3.4, fill="#c9a640", stroke="#7a5a10", sw=1)
                # selitteet
                if where == "below":
                    s.text((min(xs) + max(xs)) / 2, oy + H + 36, f"{ref} {name}", 12, "middle", "#222", True)
                    for (x, y), (_, _, pn) in zip(pts, pins):
                        s.text(x, oy + H + 18, pn, 9 if kind == "xh" else 10, "middle", "#222", True)
                elif where in ("left", "right"):
                    d = inward(xs[0])           # nimet levyn sisäpuolelle
                    if where == "left":
                        s.text(xs[0] + P * 0.8 * d, min(ys) - P * 0.9, f"{ref} {name}", 13,
                               "start" if d > 0 else "end", "#fff", True)
                    for (x, y), (_, _, pn) in zip(pts, pins):
                        s.text(x + P * 0.75 * d, y + 4, pn, 10, "start" if d > 0 else "end", "#fff", True)
        return xy

    xyL = panel(30, 90, FLIP, True)
    xyR = panel(30 + W + 200, 90, not FLIP, False)
    # paneelien otsikot
    s.text(30 + W / 2, 86, "KOMPONENTTIPUOLI" + (" (ESP moduuli ylöspäin)" if FLIP else ""), 15, "middle",
           "#1b4f8a", True)
    s.text(30 + W + 200 + W / 2, 86, "JUOTOSPUOLI" + (" (levy käännettynä)" if FLIP else " (peilattu)"), 15,
           "middle", "#1b4f8a", True)
    # J4/J6 nimet
    x, y = xyL(25, 0)
    if FLIP:
        x, y = xyL(25, 4)
        s.text(x - 6, y + 4, "J4 OLED (I²C)", 12, "start", "#fff", True)
    else:
        s.text(x + 18, y + 4, "J4 OLED 1,3\" (I²C)", 13, "start", "#222", True)
        s.text(x + 18, y + 22, "3V3 · GND · SDA · SCL", 12, "start", "#444")
    x, y = xyL(25, 8)
    s.text(x + (4 if FLIP else -4), y - 26, "J6 HAN", 13, "start" if FLIP else "end", "#fff", True)
    x, y = xyL(23, 1)
    # selite
    lx, ly = 30 + W + 20, 200
    s.text(lx, ly, "Johtimet", 14, bold=True)
    legend = [("5V", "5 V (USB/VIN)"), ("GND", "GND"), ("3V3", "3,3 V"), ("34", "GPIO34 anturi"),
              ("25", "GPIO25 rele"), ("TAK", "TAKAISIN 13 kelt."), ("OK", "OK 27 valk."), ("ALAS", "ALAS 33 oranssi"),
              ("YLOS", "YLÖS 32 sininen"), ("SDA", "SDA GPIO21"), ("SCL", "SCL GPIO22"),
              ("LEDG", "GPIO16 vihreä"), ("LEDR", "GPIO17 punainen"), ("HAN", "GPIO23 HAN-data")]
    for i, (k, t) in enumerate(legend):
        yy = ly + 22 + i * 22
        if k in BTN_NETS:
            s.line([(lx, yy - 4), (lx + 26, yy - 4)], "#111", 9)
        s.line([(lx, yy - 4), (lx + 26, yy - 4)], C[k], 6)
        s.text(lx + 32, yy, t, 12)
    yy = ly + 22 + len(legend) * 22 + 20
    for t in ["Osat", "R1 47 kΩ  GPIO34–GND", "C1 100 nF  GPIO34–GND", "C2 10 µF elko", "  + GPIO34, − GND",
              "R2, R3 1 kΩ  LED-vastukset", "R4 10 kΩ  HAN-ylösveto", "", "Liittimet", "J1+J2+J5: 16 paikan rima", "B'Y–B'J (× = jalka pois)", "J3 napit JY–NY: kelt.·valk.·", "  oranssi·sin.·GND harmaa",
              "J4, J6 urosrima", "J4 → OLED: SDA/SCL", "  ristiin kaapelissa", "J6 HAN (valinnainen):", "  DATA·+5V·DREQ·GND", "  = RJ12 5·1·2·3", "  5 → IA, 3 → LA,", "  2 → releen DC+ (5 V)"]:
        s.text(lx, yy, t, 12, bold=t in ("Osat", "Liittimet"))
        yy += 18
    s.text(30, H + 170, "Saman solmun kontaktit yhdistetään levyllä: GND-kisko alareunassa (napit, rele DC−, "
                        "anturisolmu, LEDit, ESP GND), anturisolmu GPIO34 = J2 + R1 + C1 + C2,", 14, col="#333")
    s.text(30, H + 192, "5 V saraketta Z pitkin releelle. Juotospuolen johtimet: tinattu "
                        "kuparilanka tai juotesillat. Kaksi risteävää yhteyttä eristetyllä hyppylangalla "
                        "komponenttipuolella: GPIO25 → J1 IN1 ja 3V3 → J4 (sarake T).", 14, col="#333")
    s.text(30, H + 214, "ESP32 naarasrimoihin moduuli ylöspäin (vaihdettavissa). Oikean puoleisen kuvan värit: juotospuolen "
                        "johtimet. Vapaat ESP:n pinnit jäävät kytkemättä.", 14, col="#333")
    s.text(30, H + 236, "Johdinten reitit on tarkistettu ohjelmallisesti: kaksi eri verkkoa eivät jaa samaa "
                        "reikää. Reikämäärä ja ESP:n rivien väli mitattu kuvasta 18.12.; kiinnitysreikien paikat arvioita.", 14, col="#666", italic=True)
    path = os.path.join(OUT, "ESP32_termostaatti_v2_reikalevy.svg")
    s.save(path)
    return path, s.w, s.h


# =====================================================================
# 2) Periaatekaavio
# =====================================================================
def schematic_svg():
    s = Svg(1500, 1290)
    s.text(30, 40, "ESP32-lattiatermostaatti v2 – kytkentäkaavio (OLED 1,3\", 4 nappia, 2 LEDiä)", 22, bold=True)
    s.text(30, 64, "Kaikki pienjänniteliitännät reikälevyn kautta (J1–J6). 230 V vain relemoduulin "
                   "kuormapuolella.", 14, col="#555")
    # alueet
    s.rect(20, 80, 330, 940, fill="#fdecea", stroke="none")
    s.rect(350, 80, 1130, 940, fill="#eaf6ec", stroke="none")
    s.line([(350, 80), (350, 1020)], "#c0392b", 2.5, dash="10 6")
    s.text(36, 106, "230 V", 17, bold=True, col="#a93226")
    s.text(1460, 106, "Pienjännite 5 V / 3,3 V", 17, "end", "#1e8449", True)

    # ESP32
    ex, ey, ew, eh = 640, 150, 260, 560
    s.rect(ex, ey, ew, eh, fill="#20262e", stroke="#000", sw=2, rx=8)
    s.text(ex + ew / 2, ey + 34, "ESP32", 24, "middle", "#fff", True)
    s.text(ex + ew / 2, ey + 56, "NodeMCU-32S (38-pin)", 13, "middle", "#ccc")
    lpins = [("5V", 120), ("GND-kisko", 165), ("GPIO25", 230), ("GPIO13", 300), ("GPIO27", 335), ("GPIO33", 370),
             ("GPIO32", 405), ("GPIO34", 470), ("3V3", 535)]
    rpins = [("3V3*", 120), ("GPIO21 SDA", 210), ("GPIO22 SCL", 245), ("GPIO16", 330),
             ("GPIO17", 380), ("GND", 430), ("GPIO23", 500)]
    L, R = {}, {}
    for n, dy in lpins:
        y = ey + dy
        s.line([(ex - 18, y), (ex, y)], "#000", 2)
        s.text(ex + 8, y + 5, n.replace("*", ""), 13, col="#fff")
        L[n] = (ex - 18, y)
    for n, dy in rpins:
        y = ey + dy
        s.line([(ex + ew, y), (ex + ew + 18, y)], "#000", 2)
        s.text(ex + ew - 8, y + 5, n.replace("*", ""), 13, "end", "#fff")
        R[n] = (ex + ew + 18, y)
    s.text(ex + ew - 8, ey + 120 + 20, "(sama 3V3-nasta)", 10, "end", "#aaa")

    def dot(x, y, col="#222"):
        s.circ(x, y, 4.5, fill=col, stroke=col, sw=1)

    def gnd(x, y):
        s.line([(x, y), (x, y + 12)], C["GND"], 2)
        s.line([(x - 12, y + 12), (x + 12, y + 12)], C["GND"], 2.5)
        s.line([(x - 7, y + 17), (x + 7, y + 17)], C["GND"], 2.5)
        s.line([(x - 3, y + 22), (x + 3, y + 22)], C["GND"], 2.5)

    def res(x, y, vertical, label, col="#333"):
        if vertical:
            s.rect(x - 8, y - 24, 16, 48, fill="#fff", stroke=col, sw=2)
            s.text(x + 14, y + 5, label, 13)
        else:
            s.rect(x - 24, y - 8, 48, 16, fill="#fff", stroke=col, sw=2)
            s.text(x, y - 14, label, 13, "middle")

    # ---------- relemoduuli ----------
    rx0, ry0 = 380, 160
    s.rect(rx0, ry0, 170, 150, fill="#c0392b", stroke="#7b241c", sw=2, rx=6)
    s.text(rx0 + 85, ry0 + 24, "Relemoduuli", 15, "middle", "#fff", True)
    s.text(rx0 + 85, ry0 + 42, "JQC-3FF, jumpperi High", 11, "middle", "#fde")
    for i, (n, net) in enumerate([("DC+", "5V"), ("DC−", "GND"), ("IN1", "25")]):
        y = ry0 + 70 + i * 28
        s.text(rx0 + 160, y + 5, n, 13, "end", "#fff", True)
        s.circ(rx0 + 170, y, 4, fill="#fff")
    # J1-johtimet
    y5, yg, yi = ry0 + 70, ry0 + 98, ry0 + 126
    s.line([(rx0 + 170, y5), (560, y5), (560, L["5V"][1]), L["5V"]], C["5V"], 3)
    s.line([(rx0 + 170, yg), (580, yg), (580, L["GND-kisko"][1]), L["GND-kisko"]], C["GND"], 3)
    s.line([(rx0 + 170, yi), (600, yi), (600, L["GPIO25"][1]), L["GPIO25"]], C["25"], 3)
    s.text(565, y5 - 6, "J1", 12, bold=True, col="#555")
    # 230 V puoli
    s.text(rx0 + 10, ry0 + 70, "COM1", 12, col="#fff")
    s.text(rx0 + 10, ry0 + 100, "NO1", 12, col="#fff")
    for yy, t in ((ry0 + 66, "L syöttö (ruskea)"), (ry0 + 96, "lattiakaapeli (musta)")):
        s.line([(rx0, yy), (60, yy)], "#7b241c", 3)
        s.circ(rx0, yy, 4, fill="#fff", stroke="#7b241c")
        s.text(64, yy - 8, t, 12, col="#7b241c")
    s.text(40, ry0 + 150, "N: syötön sininen + kaapelin sininen Wagossa", 12, col="#7b241c")
    s.text(40, ry0 + 168, "PE + kaapelin punos rasiassa", 12, col="#7b241c")

    # ---------- anturi, R1 C1 C2 ----------
    y34 = L["GPIO34"][1]
    y33 = L["3V3"][1]
    nx = 470                         # NTC
    s.line([L["3V3"], (nx, y33), (nx, y34 + 50)], C["3V3"], 3)
    s.rect(nx - 30, y34 + 50, 60, 70, fill="#fff", stroke=C["34"], sw=2)
    s.text(nx, y34 + 80, "NTC", 14, "middle", bold=True)
    s.text(nx, y34 + 98, "47 k/25 °C", 11, "middle")
    s.text(nx - 40, y34 + 140, "J2: lattia-anturi (Ensto)", 12, col="#555")
    s.line([(nx, y34 + 120), (nx, y34 + 170), (560, y34 + 170)], C["34"], 3)
    s.line([L["GPIO34"], (560, y34), (560, y34 + 230)], C["34"], 3)
    dot(560, y34 + 170, C["34"])
    for i, (lab, kind) in enumerate([("R1 47 kΩ", "R"), ("C1 100 nF", "C"), ("C2 10 µF", "E")]):
        x = 410 + i * 75
        yt = y34 + 230
        s.line([(560, yt), (x, yt), (x, yt + 20)], C["34"], 3)
        dot(x, yt, C["34"]) if x != 560 else None
        if kind == "R":
            res(x, yt + 44, True, "")
        elif kind == "C":
            s.line([(x, yt + 20), (x, yt + 38)], "#333", 2)
            s.line([(x - 14, yt + 38), (x + 14, yt + 38)], "#333", 3)
            s.line([(x - 14, yt + 48), (x + 14, yt + 48)], "#333", 3)
            s.line([(x, yt + 48), (x, yt + 68)], "#333", 2)
        else:
            s.line([(x, yt + 20), (x, yt + 38)], "#333", 2)
            s.line([(x - 14, yt + 38), (x + 14, yt + 38)], "#333", 3)
            s.add(f'<path d="M{x - 14},{yt + 52} Q{x},{yt + 44} {x + 14},{yt + 52}" fill="none" stroke="#333" '
                  f'stroke-width="3"/>')
            s.line([(x, yt + 48), (x, yt + 68)], "#333", 2)
            s.text(x - 20, yt + 34, "+", 14, "middle", bold=True)
        s.line([(x, yt + 68), (x, yt + 80)], C["GND"], 2)
        s.text(x, yt + 116, lab, 12, "middle")
    s.line([(410, y34 + 310), (560, y34 + 310)], C["GND"], 2.5)
    gnd(485, y34 + 310)
    s.text(380, y34 + 370, "C2 = lisäkonkka 50 Hz:n häiriöön (rinnan C1:n kanssa,", 12, col="#555")
    s.text(380, y34 + 386, "rajataajuus ~0,6 Hz). Juota kaikki kolme J2:n viereen.", 12, col="#555")

    # ---------- napit ----------
    bx = 380
    btns = [("GPIO13", "TAKAISIN", "TAK", "keltainen"), ("GPIO27", "OK", "OK", "valkoinen"),
            ("GPIO33", "ALAS", "ALAS", "oranssi"), ("GPIO32", "YLÖS", "YLOS", "sininen")]
    s.text(bx, L["GPIO13"][1] - 40, "J3: napit 6×6 (kannessa), sisäiset ylösvedot", 12, col="#555")
    for i, (pin, lab, net, vari) in enumerate(btns):
        y = L[pin][1]
        x = bx + 10 + i * 0
        s.line([L[pin], (520, y)], "#111", 6)
        s.line([L[pin], (520, y)], C[net], 3.5)
        s.text(580, y - 7, vari, 11, "middle", "#444")
        s.line([(520, y), (500, y - 12)], "#333", 2.5)
        s.circ(520, y, 3, fill="#333")
        s.line([(500, y), (440, y)], C["GND"], 2)
        s.circ(500, y, 3, fill="#333")
        s.text(510, y - 14, lab, 11, "middle")
    s.line([(440, L["GPIO13"][1]), (440, L["GPIO32"][1] + 20)], C["GND"], 2.5)
    gnd(440, L["GPIO32"][1] + 20)

    # ---------- LCD ----------
    lx0, ly0 = 1080, 140
    s.rect(lx0, ly0, 360, 180, fill="#1f4fa0", stroke="#0b2a5a", sw=2, rx=6)
    s.rect(lx0 + 60, ly0 + 18, 240, 120, fill="#05070a", stroke="#333", sw=2)
    s.text(lx0 + 70, ly0 + 38, "Lämmitys pois", 13, col="#bfe9ff")
    s.text(lx0 + 290, ly0 + 38, "HA", 13, "end", "#bfe9ff")
    s.text(lx0 + 180, ly0 + 92, "24.7°C", 38, "middle", "#bfe9ff", True)
    s.text(lx0 + 70, ly0 + 128, "Tavoite 25.0° Koti", 13, col="#bfe9ff")
    s.text(lx0 + 290, ly0 + 128, "21:40", 13, "end", "#bfe9ff")
    s.text(lx0 + 180, ly0 + 158, "OLED 1,3\" 128 × 64, I²C 0x3C (SH1106)", 12, "middle", "#fff")
    # 22.12.: moduulin todellinen järjestys VDD GND SCK SDA (J4: 3V3 GND SDA SCL → kaksi viimeistä ristiin kaapelissa)
    pins = [("VDD", "3V3*"), ("GND", "GND"), ("SCK", "GPIO22 SCL"), ("SDA", "GPIO21 SDA")]
    cols = {"3V3*": C["3V3"], "GND": C["GND"], "GPIO21 SDA": C["SDA"], "GPIO22 SCL": C["SCL"]}
    for i, (pn, net) in enumerate(pins):
        y = R[net][1]
        x = 980 + i * 20
        s.line([R[net], (x, y), (x, ly0 + 200 + i * 0), ], cols[net], 3) if False else None
        yb = ly0 + 206 + i * 9                       # jokaiselle johtimelle oma korkeus, ettei viivat peitä toisiaan
        xv = lx0 - 20 - i * 14
        s.line([R[net], (xv, y), (xv, yb), (lx0 + 40 + i * 70, yb), (lx0 + 40 + i * 70, ly0 + 180)], cols[net], 3)
        s.text(lx0 + 46 + i * 70, ly0 + 197, pn, 12, "start", bold=True)
    s.text(lx0, ly0 + 252, "Kortin J4: 3V3 · GND · SDA · SCL. Moduuli: VDD · GND · SCK · SDA.", 12, col="#555")
    s.text(lx0, ly0 + 269, "Kaapelin kaksi viimeistä johtoa ristiin (todettu toimivaksi 21.12.).", 12, col="#c0392b", bold=True)

    # ---------- LEDit ----------
    for i, (pin, col, lab) in enumerate([("GPIO16", C["LEDG"], "vihreä: HA-yhteys"),
                                        ("GPIO17", C["LEDR"], "punainen: lämmitys / vika")]):
        y = R[pin][1]
        s.line([R[pin], (990, y)], col, 3)
        res(1014, y, False, "R2 1 kΩ" if i == 0 else "R3 1 kΩ")
        s.line([(1038, y), (1090, y)], col, 3)
        # LED-symboli
        s.add(f'<path d="M1090,{y - 12} L1090,{y + 12} L1112,{y} Z" fill="{col}" stroke="#333" stroke-width="1.5"/>')
        s.line([(1112, y - 12), (1112, y + 12)], "#333", 2.5)
        s.line([(1112, y), (1170, y)], C["GND"], 2)
        s.text(1180, y + 5, lab, 13)
    s.line([(1170, R["GPIO16"][1]), (1170, R["GND"][1] if False else R["GPIO17"][1] + 30)], C["GND"], 2.5)
    gnd(1170, R["GPIO17"][1] + 30)
    s.text(990, R["GPIO16"][1] - 30, "J5: 3 mm LEDit kannessa, PWM-himmennys", 12, col="#555")

    # ---------- HAN (valinnainen) ----------
    y = R["GPIO23"][1]
    s.line([R["GPIO23"], (1110, y)], C["HAN"], 3)
    dot(1010, y, C["HAN"])
    res(1010, y - 40, True, "R4 10 kΩ")
    s.line([(1010, y - 64), (1010, y - 80)], C["3V3"], 2.5)
    s.text(1010, y - 86, "3V3", 12, "middle", C["3V3"], True)
    s.line([(1010, y - 16), (1010, y)], C["HAN"], 3)
    hx0, hy0 = 1110, y - 30
    s.rect(hx0, hy0, 240, 150, fill="#fff", stroke=C["HAN"], sw=2, rx=6)
    s.text(hx0 + 120, hy0 - 8, "J6 → RJ12 → mittarin HAN-portti (valinnainen)", 12, "middle", "#555")
    for i, (pn, lab) in enumerate([("5", "DATA (avoin kollektori)"), ("1", "+5 V (mittari)"),
                                   ("2", "Data Request"), ("3", "GND")]):
        s.text(hx0 + 12, hy0 + 34 + i * 32, f"{pn}", 13, bold=True)
        s.text(hx0 + 52, hy0 + 34 + i * 32, lab, 13)
    s.line([(hx0 + 240, hy0 + 30 + 64), (hx0 + 262, hy0 + 30 + 64), (hx0 + 262, hy0 + 30 + 40)], C["5V"], 2.5)
    s.text(hx0 + 262, hy0 + 30 + 32, "+5 V", 12, "middle", C["5V"], True)
    s.text(hx0 + 12, hy0 + 172, "2 → +5 V (releen DC+-ruuvi). 1, 4 ja 6 jäävät irti.", 12, col="#c0392b", bold=True)
    s.line([(hx0 + 2, hy0 + 30 + 96), (1060, hy0 + 126), (1060, hy0 + 150)], C["GND"], 2.5)
    gnd(1060, hy0 + 150)
    s.text(1000, y + 24, "UART RX 115200,", 11, "middle", "#555")
    s.text(1000, y + 38, "inverted: true", 11, "middle", "#555")

    # GND ESP
    s.line([R["GND"], (940, R["GND"][1]), (940, R["GND"][1] + 14)], C["GND"], 2.5)
    gnd(940, R["GND"][1] + 14)

    # huomiot
    ny = 1060
    notes = [
        "Huomiot",
        "• Rele GPIO25 (jumpperi High → rele päästää, kun ESP käynnistyy). Napit maahan, ESP:n sisäiset ylösvedot "
        "(INPUT_PULLUP).",
        "• Vältetyt pinnit: 0, 2, 5, 12, 15 (käynnistystila), 6–11 (flash), 26 varattu B-version turvareleelle K2. "
        "5V:n vieressä oleva 'GND' on CMD – ei kytketä.",
        "• OLED on 3,3 V:ssa (VDD ESP:n 3V3:sta) → I²C-linjat 3,3 V, ei tasonmuunnosta. Moduulin omat ylösvedot riittävät.",
        "• Näytön kirkkaus (kontrasti) ja LEDien kirkkaus 0–100 % valikosta ja HA:sta. Näyttö sammuu aikakatkaisun "
        "jälkeen (OLED ei pala kiinni).",
        "• J6 HAN valinnainen: DATA (5 → IA), GND (3 → LA) ja Data Request (2) → 5 V releen DC+-ruuviliittimestä. Ilman 5 V:a "
        "mittari (L+G E360) ei lähettänyt mitään (todettu 22.12.).",
        "• C2 (10 µF elko) on aiemmin puhuttu lisäkonkka: suodattaa anturijohtoon 230 V:sta kytkeytyvää 50 Hz:n "
        "häiriötä yhdessä ohjelmasuodatuksen kanssa.",
    ]
    for i, t in enumerate(notes):
        s.text(30, ny + i * 24, t, 14 if i else 16, bold=(i == 0), col="#222" if i else "#000")
    path = os.path.join(OUT, "ESP32_termostaatti_v2_kytkenta.svg")
    s.save(path)
    return path, s.w, s.h


def render_png(svg, w, h):
    png = svg[:-4] + ".png"
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                    f"--screenshot={png}", "file://" + svg], check=True, capture_output=True, timeout=60)
    return png


if __name__ == "__main__":
    for f in (board_svg, schematic_svg):
        p, w, h = f()
        print(render_png(p, w, h))
