"""ESP32-lattiatermostaatin kotelo v2, PYSTYMALLI (18.12.2026): 1,3" OLED kanteen, 4 nappia, 2 LEDiä, reikälevy pohjalle.

Edestä katsottuna (seinään asennettuna): x oikealle, y ylös, z seinästä poispäin.
  230 V -lokero YLHÄÄLLÄ: relemoduuli pystyssä (kuormaliittimet ylös), moduulin pienjännitepää (optot, ohjauspiikit)
         ulottuu väliseinän aukon alta pienjänniteosaan kuten v1:ssä.
  Pienjänniteosa ALHAALLA: 7×9 cm reikälevy pystyssä (ESP32 naarasrimoissa), USB-C alaseinästä suoraan alas.
         Kannessa OLED ja nappipaneeli. Alanurkkien kansiruuvitornit alkavat ESP:n yläpuolelta (levy ulottuu nurkkiin).
  Johdot seinärasiasta pohjan rei'istä: Ø14 (L sisään + L ulos) 230 V -lokeroon ja Ø8 (anturi) pienjänniteosaan
         väliseinän molemmin puolin. Seinärasia (kojerasia Ø ~71, ruuvijako 60) kotelon keskilinjalla.
  napit: 4 erillistä hattua (kotelo_v2_napit.stl).
Ajo: python kotelo_v2.py
"""
import os, struct
import numpy as np
from manifold3d import Manifold, CrossSection

SEG = 48
WALL, FLOOR, LID = 2.4, 2.4, 2.4

# --- reikälevy 7 × 9 cm pystyssä: 70 leveä (x), 90 korkea (y), ESP:n USB-pää alas ---
PB_L, PB_W, PB_T = 70.0, 90.0, 1.6       # x, y (7×9 cm, 26 saraketta × 31 riviä)
IL = 80.0                                # sisäleveys
PB_X0 = (IL - PB_L) / 2
PB_X1 = PB_X0 + PB_L
PB_Y0 = 0.6                              # USB-pää alaseinää vasten
PB_Y1 = PB_Y0 + PB_W
PB_Z = 5.0                               # korokkeiden korkeus (levyn alapinta)
# kulmareiät mitattu 18.12.: keskiöt 83,21 × 65,01, Ø3,14 → M2,5. Levyn reunasta: pitkä sivu 3,395, lyhyt 2,495.
PB_HOLE_IX, PB_HOLE_IY = (PB_L - (68.15 - 3.14)) / 2, (PB_W - (86.35 - 3.14)) / 2
PB_PILOT = 2.1
HEADER_H = 8.5                           # naarasriman korkeus, TARKISTA
ESP_PCB = 1.6
USB_Z = PB_Z + PB_T + HEADER_H + ESP_PCB + 1.6     # USB-C:n keskikohta
# 20.12.2026: levy KÄÄNNETTY (ESP moduuli ylöspäin, ks. kytkenta_v2.py FLIP). Asennettuna USB-pää (rivi A) alas,
# edestä katsottuna sarake 1 VASEMMALLA (releen puolella), sarake 26 (J4) oikealla.
# (18.12. versio: sarake 1 oikealla, USB_X = PB_X1 - (...) → USB 5,08 mm oikeammalla.)
# USB-liitin sarakkeiden 12 ja 13 välissä: sarake 1 on 3,25 mm levyn reunasta.
USB_X = PB_X0 + (3.25 + 11.5 * 2.54)
USB_W, USB_H = 13.5, 9.0                 # aukko, johon myös USB-C-pistokkeen runko mahtuu
ESP_Y0 = PB_Y0 + 1.3                     # ESP:n USB-pää

# --- relemoduuli pystyssä (2-kanavainen 50 × 41; 1-kanavainen sopii samoihin torneihin) ---
# v1:n moduulikoordinaatit pitkää sivua pitkin: kuormaliittimet 0–8, releet 9–31, optot + piikit 31–50.
# Tässä pitkä sivu y-suunnassa, optopää alas: väliseinä moduulin kohdassa 31 (eli 19 mm moduulin alareunasta).
REL_W, REL_L = 41.0, 50.0
MX = 2.5                                 # moduulin vasen reuna
MY = PB_Y1 + 1.0                         # moduulin alareuna (reikälevyn yläpuolella)
STAND_H, STAND_D, PILOT = 5.0, 6.5, 2.6
REL_HOLES = [(MX + v, MY + u) for v in (2.75, 23.25, 38.25) for u in (2.75, 47.25)]
DIV_Y = MY + 19.0                        # väliseinän alapinta
DIV_NOTCH_Z = 23.0
IW = MY + REL_L + 10.0                   # sisäkorkeus: 10 mm johdoille kuormaliittimien yläpuolella
IH = 50.0                                # sisäsyvyys

# --- seinärasia ja pohjan reiät ---
BOX_X, BOX_Y = 43.0, DIV_Y + WALL / 2     # rasian keskiö: väliseinän kohdalla, 3 mm keskilinjasta oikealle
BOX_D = 53.0                             # rasian aukko vähintään: vanhan termostaatin runko Ø53 meni siihen (18.12.)
HV_D, SENS_D = 14.0, 8.0
HV_HOLE = (MX + REL_W + 2.0 + HV_D / 2, DIV_Y + WALL + 1.0 + HV_D / 2)
SENS_HOLE = (HV_HOLE[0], DIV_Y - 1.0 - SENS_D / 2 - 4.0)

# --- OLED 1,3" I²C, mitattu 18.12.2026. Moduulin koordinaatit: x lasin pitkä sivu, y = 0 piikkirimareuna ---
OL_L, OL_W = 35.7, 33.7                  # piirilevy
OL_HX, OL_HY = 30.56, 28.61              # kiinnitysreikien keskiövälit (Ø3,14 → M2,5)
OL_GLASS_L = 34.45                       # lasin leveys
OL_VIS_Y0, OL_VIS_H = 6.0, 18.25         # lasin näkyvä osa: 6 mm piikkirimareunasta, 18,25 korkea
OL_GLASS_Y1 = 29.0                       # lasin alaosan (ohjainpiiri) loppu piikkirimareunasta – ARVIO
OL_STANDOFF = 2.15                       # lasin pinta → piirilevyn etupinta (koepala 18.12.: OLED istuu hyvin)
OL_WIN_L, OL_WIN_W = 31.4, 16.4          # ikkuna (koepala 18.12.: keskellä)

# --- käyttöpaneeli: 3 × 7 cm reikälevy kokonaisena ---
PN_L, PN_W = 70.0, 30.18                 # 24 × 10 reikää, 2,54
PN_CX = IL / 2
PN_Y0 = 8.5                              # alanurkkien kansiruuvitornien yläpuolella
PN_CY = PN_Y0 + PN_W / 2
PN_DEPTH = 8.0                           # paneelin yläpinta kannen sisäpinnasta
PN_HOLES = [(sx * 65.9 / 2, sy * 26.11 / 2) for sx in (-1, 1) for sy in (-1, 1)]  # levyn omat Ø2-kulmareiät (mitattu 18.12.)
PN_PILOT = 1.7                           # M1,7×6 uppokanta (kokeiltu 18.12.: tiukka, hyvä): ote 4,4, syvyys 7,5
BTN_X = [-19.05, -6.35, 6.35, 19.05]     # TAKAISIN, ALAS, YLÖS, OK (paneelin keskeltä)
BTN_D = 6.8                              # reikä hatun varrelle Ø6
LED_X = [-26.67, 26.67]                  # vihreä vasen, punainen oikea
LED_D = 3.5                              # 3 mm LED

OL_CX = PN_CX
OL_Y0 = PN_Y0 + PN_W + 2.8               # moduulin piikkirimareuna (rima nappien puolella), sama väli kuin koepalassa
OL_HOLES = [(OL_CX + sx * OL_HX / 2, OL_Y0 + (OL_W - OL_HY) / 2 + j * OL_HY) for sx in (-1, 1) for j in (0, 1)]
OL_WIN_CY = OL_Y0 + OL_VIS_Y0 + OL_VIS_H / 2


def cube(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, z1, d, d2=None):
    return Manifold.cylinder(z1 - z0, d / 2, (d2 if d2 else d) / 2, SEG).translate([x, y, z0])


def cyl_x(x0, x1, y, z, d):
    return Manifold.cylinder(x1 - x0, d / 2, d / 2, SEG).rotate([0, 90, 0]).translate([x0, y, z])


def cyl_y(y0, y1, x, z, d):
    return Manifold.cylinder(y1 - y0, d / 2, d / 2, SEG).rotate([-90, 0, 0]).translate([x, y0, z])


def slot_x(x0, x1, y, z, w, h):
    r = min(w, h) / 2
    a = cyl_x(x0, x1, y - (w / 2 - r), z, 2 * r)
    b = cyl_x(x0, x1, y + (w / 2 - r), z, 2 * r)
    return Manifold.hull(a + b)


def prism(pts2d, z0, z1):
    cs = CrossSection([pts2d])
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def slot_y(y0, y1, x, z, w, h):
    r = min(w, h) / 2
    a = cyl_y(y0, y1, x - (w / 2 - r), z, 2 * r)
    b = cyl_y(y0, y1, x + (w / 2 - r), z, 2 * r)
    return Manifold.hull(a + b)


CORNERS = [(3.5, 3.5), (IL - 3.5, 3.5), (3.5, IW - 3.5), (IL - 3.5, IW - 3.5)]
LOW_TOWER_Z = 26.0                       # alanurkkien tornit alkavat tästä (ESP + levyn komponentit alla)

# ======================= pohja =======================
body = cube(-WALL, IL + WALL, -WALL, IW + WALL, -FLOOR, IH) - cube(0, IL, 0, IW, 0, IH + 1)
for (x, y) in CORNERS:
    if y < IW / 2:
        # riippuva torni: 45° kartio nurkan seiniin, tulostuu ilman tukea
        cx_, cy_ = (0.0 if x < IL / 2 else IL), 0.0
        body += Manifold.hull(cyl(x, y, LOW_TOWER_Z, IH, 7.0) +
                              cube(min(cx_, x), max(cx_, x), cy_, y, LOW_TOWER_Z - 5.0, LOW_TOWER_Z - 4.99))
    else:
        body += cyl(x, y, 0, IH, 7.0)
    body -= cyl(x, y, IH - 14, IH + 1, PILOT)
# relemoduulin tornit
for (x, y) in REL_HOLES:
    body += cyl(x, y, 0, STAND_H, STAND_D)
    body -= cyl(x, y, -1.0, STAND_H + 1, PILOT)
# väliseinä (vaakasuora), aukko moduulille alhaalla, yläreuna 3,5 mm kannen alapuolella (kannen ripa jatkaa)
div = cube(0, IL, DIV_Y, DIV_Y + WALL, 0, IH - 3.5)
div -= cube(MX - 1.5, MX + REL_W + 1.5, DIV_Y - 1, DIV_Y + WALL + 1, -1, DIV_NOTCH_Z)
body += div
# johdot seinärasiasta
for (hx, hy), d in ((HV_HOLE, HV_D), (SENS_HOLE, SENS_D)):
    body -= cyl(hx, hy, -FLOOR - 1, 1, d)
    body -= cyl(hx, hy, -0.8, 0.01, d, d + 1.6)              # 45° viiste sisäpuolelle (eristeen suojaus)
    body -= cyl(hx, hy, -FLOOR - 0.01, -FLOOR + 0.8, d + 1.6, d)   # ja seinäpuolelle
for (hx, hy), d in ((HV_HOLE, HV_D), (SENS_HOLE, SENS_D)):
    assert ((hx - BOX_X) ** 2 + (hy - BOX_Y) ** 2) ** 0.5 + d / 2 <= BOX_D / 2 - 1.5, "reikä rasian aukon ulkopuolella"
assert HV_HOLE[1] - HV_D / 2 >= DIV_Y + WALL + 0.5 and SENS_HOLE[1] + SENS_D / 2 <= DIV_Y - 0.5
assert SENS_HOLE[1] - SENS_D / 2 >= PB_Y1 + 0.5
ax, ay = HV_HOLE[0] + 10.0, HV_HOLE[1] + 8.0                      # nippusideankkuri L-johtimille
body += cube(ax - 4, ax + 4, ay - 5, ay + 5, 0, 5) - cube(ax - 2, ax + 2, ay - 6, ay + 6, 1.0, 3.2)
sx_, sy_ = SENS_HOLE[0] + 12.0, SENS_HOLE[1]                    # nippusideankkuri anturijohdolle
body += cube(sx_ - 4, sx_ + 4, sy_ - 5, sy_ + 5, 0, 5) - cube(sx_ - 2, sx_ + 2, sy_ - 6, sy_ + 6, 1.0, 3.2)
assert sx_ + 4 < IL - 0.5 and sy_ - 5 > PB_Y1 + 0.5 and sy_ + 5 < DIV_Y - 0.5
# reikälevyn korokkeet
PB_HOLES = [(x, y) for x in (PB_X0 + PB_HOLE_IX, PB_X1 - PB_HOLE_IX) for y in (PB_Y0 + PB_HOLE_IY, PB_Y1 - PB_HOLE_IY)]
for (x, y) in PB_HOLES:
    body += cyl(x, y, 0, PB_Z, 6.0)
    body -= cyl(x, y, -1.0, PB_Z + 1, PB_PILOT)        # 6 syvä: M2,5×6 uppokanta (ote 4,4)
# USB-C alaseinään
body -= slot_y(-WALL - 1, 1, USB_X, USB_Z, USB_W, USB_H)
# seinäkiinnitysreiät, kartioupotus sisäpuolelta: alhaalla reikälevyn alla (kiinnitä ennen levyä), ylhäällä 230 V -lokerossa
WALL_SCREWS = [(IL / 2, 30.0), (IL - 14.0, IW - 7.0)]
for (x, y) in WALL_SCREWS:
    assert ((x - BOX_X) ** 2 + (y - BOX_Y) ** 2) ** 0.5 > 71 / 2 + 3, "seinäruuvi rasian kohdalla"
    body -= cyl(x, y, -FLOOR - 1, 1, 4.5)
    body -= cyl(x, y, -2.25, 0.01, 4.5, 9.0)

# ======================= kansi (z=0 = kannen ulkopinta, tulostetaan ulkopinta alas) =======================
# Rakennetaan pohjan x/y-koordinaateissa ja peilataan lopuksi x:n suhteen kuten v1:ssä.
lid = cube(-WALL, IL + WALL, -WALL, IW + WALL, 0, LID)
lip = cube(0.3, IL - 0.3, 0.3, IW - 0.3, LID, LID + 3.0) - cube(1.9, IL - 1.9, 1.9, IW - 1.9, LID - 1, LID + 4)
for (x, y) in CORNERS:
    lip -= cyl(x, y, LID - 1, LID + 4, 8.0)
lid += lip
# kannen kulmaruuvit (M3 uppokanta pohjan kulmatornien Ø2,6-ohjausreikiin) – puuttui 18.12. tulostetusta kannesta
for (x, y) in CORNERS:
    lid -= cyl(x, y, -1, LID + 4, 3.4)
    lid -= cyl(x, y, -0.01, 1.7, 6.8, 3.4)
lid += cube(2.0, IL - 2.0, DIV_Y, DIV_Y + WALL, LID - 0.01, LID + 3.5 - 0.3)
# OLED: lasi nojaa kannen sisäpintaan, piirilevy ruuvataan takaa M2,5-ruuveilla matalien tornien päähän.
# Kaukaisten (lasin alaosan puoleisten) tornien halkaisija pienempi, jotta ne eivät osu lasiin.
for (x, y) in OL_HOLES:
    far = y > OL_Y0 + OL_W / 2
    d = 4.4 if far else 5.5
    lid += cyl(x, y, LID - 0.01, LID + OL_STANDOFF, d)
    lid -= cyl(x, y, 0.8, LID + OL_STANDOFF + 1, 2.1)   # M2,5×5 uppokanta: ote 3,4, syvyys 3,75
# OLED-ikkuna, 45° viiste ulospäin
win_in = [(OL_CX - OL_WIN_L / 2, OL_WIN_CY - OL_WIN_W / 2), (OL_CX + OL_WIN_L / 2, OL_WIN_CY - OL_WIN_W / 2),
          (OL_CX + OL_WIN_L / 2, OL_WIN_CY + OL_WIN_W / 2), (OL_CX - OL_WIN_L / 2, OL_WIN_CY + OL_WIN_W / 2)]
win = Manifold.hull(prism(win_in, LID - 0.4, LID + 1) +
                    prism([(x + (1.6 if x > OL_CX else -1.6), y + (1.6 if y > OL_WIN_CY else -1.6)) for x, y in win_in],
                          -1, -0.99))
lid -= win
# käyttöpaneelin tornit
for (dx, dy) in PN_HOLES:
    x, y = PN_CX + dx, PN_CY + dy
    lid += cyl(x, y, LID - 0.01, LID + PN_DEPTH, 5.5)
    lid -= cyl(x, y, LID + 0.5, LID + PN_DEPTH + 1, PN_PILOT)
# nappien ja LEDien reiät
for bx in BTN_X:
    lid -= cyl(PN_CX + bx, PN_CY, -1, LID + 1, BTN_D)
for lx in LED_X:
    lid -= cyl(PN_CX + lx, PN_CY, -1, LID + 1, LED_D)
# kaiverretut symbolit nappien yläpuolelle (0,6 mm syvä, ulkopinnassa z = 0..0.6)
SY = PN_CY + 7.5
E = 0.6


def tri(cx, cy, s, d):
    """Kolmio, kärki suuntaan d: 'u', 'd', 'l'."""
    h = s / 2
    pts = {"u": [(cx, cy + h), (cx - h, cy - h), (cx + h, cy - h)],
           "d": [(cx, cy - h), (cx + h, cy + h), (cx - h, cy + h)],
           "l": [(cx - h, cy), (cx + h, cy - h), (cx + h, cy + h)]}[d]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return prism(pts if area > 0 else pts[::-1], -1, E)


syms = tri(PN_CX + BTN_X[0], SY, 4.0, "l")          # TAKAISIN ◄
syms += tri(PN_CX + BTN_X[1], SY, 4.0, "d")         # ALAS ▼
syms += tri(PN_CX + BTN_X[2], SY, 4.0, "u")         # YLÖS ▲
syms += cyl(PN_CX + BTN_X[3], SY, -1, E, 4.2) - cyl(PN_CX + BTN_X[3], SY, -2, E + 1, 2.6)   # OK ○
lid -= syms
lid_asennettu = lid.mirror([0, 0, 1]).translate([0, 0, IH + LID])   # esikatseluun: kansi paikallaan
lid = lid.mirror([1, 0, 0]).translate([IL, 0, 0])

# ======================= napinhatut (4 kpl) =======================
# Tulostetaan varsi alaspäin: varsi Ø6 (kannen läpi, ulkonee 1,5 mm), laippa Ø9 × 1,5 kannen sisäpintaa vasten
# (estää putoamisen), nysä Ø3,5 laipasta kytkimen päähän. Kytkin 6×6×5 mm → pää GAP mm kannen sisäpinnasta.
GAP = PN_DEPTH - 5.0
STEM = 1.5 + LID
caps = None
for i in range(4):
    c = cyl(0, 0, 0, STEM, 6.0) + cyl(0, 0, STEM, STEM + 1.5, 9.0) + cyl(0, 0, STEM + 1.5, STEM + GAP, 3.5)
    c = c.translate([i * 12.0, 0, 0])
    caps = c if caps is None else caps + c


def save(m, name):
    mm = m.to_mesh()
    V = np.asarray(mm.vert_properties)[:, :3]; T = np.asarray(mm.tri_verts)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".stl")
    with open(out, "wb") as fh:
        fh.write(name.encode().ljust(80, b" ")); fh.write(struct.pack("<I", len(T)))
        for t in T:
            a, b, c = V[t]; n = np.cross(b - a, c - a); n = n / (np.linalg.norm(n) or 1)
            fh.write(struct.pack("<12f", *n, *a, *b, *c) + b"\0\0")
    bb = m.bounding_box()
    print(f"{name}: {m.volume()/1000:.1f} cm3, mitat {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm")


save(body.translate([WALL, WALL, FLOOR]), "kotelo_v2_pohja")
save(lid, "kotelo_v2_kansi")
save(caps, "kotelo_v2_napit")
# koetuloste: kannesta pala, jossa OLED-ikkuna + tornit ja nappipaneelin tornit + reiät (+ napinhatut viereen)
kx0, kx1 = PN_CX - PN_L / 2 - 4.0, PN_CX + PN_L / 2 + 4.0
ky0, ky1 = 2.5, OL_Y0 + OL_W + 4.0
koe = lid ^ cube(IL - kx1, IL - kx0, ky0, ky1, -1, 30)
koe += caps.translate([IL - kx1 + 15, ky1 + 8, 0])
save(koe, "kotelo_v2_kansi_koepala")

# esikatselun haamut (pohjan koordinaatit): reikälevy + ESP, rele, OLED + paneeli kannen alla, rasia
g = cube(PB_X0, PB_X1, PB_Y0, PB_Y1, PB_Z, PB_Z + PB_T)
zt = PB_Z + PB_T + HEADER_H
g += cube(USB_X - 12.7, USB_X + 12.7, ESP_Y0, ESP_Y0 + 48.3, zt, zt + ESP_PCB)
g += cube(USB_X - 9, USB_X + 9, ESP_Y0 + 30.3, ESP_Y0 + 48.3, zt + ESP_PCB, USB_Z + 3.2)
g += cube(USB_X - 4.5, USB_X + 4.5, ESP_Y0 - 1.0, ESP_Y0 + 6.5, zt + ESP_PCB, USB_Z + 1.6)          # USB-C
for xx in (USB_X - 11.43, USB_X + 11.43):
    g += cube(xx - 1.27, xx + 1.27, ESP_Y0 + 1.3, ESP_Y0 + 47, PB_Z + PB_T, zt)
rel = cube(MX, MX + REL_W, MY, MY + REL_L, STAND_H, STAND_H + 1.6)
rel += cube(MX + 2, MX + 39, MY + 19, MY + 41, STAND_H + 1.6, STAND_H + 17)          # releet
rel += cube(MX + 5, MX + 36, MY + 42, MY + 49.5, STAND_H + 1.6, STAND_H + 11)        # kuormaliittimet
rel += cube(MX + 8, MX + 33, MY + 1, MY + 4, STAND_H + 1.6, STAND_H + 10)            # ohjauspiikit
ol_z = IH - OL_STANDOFF                  # piirilevyn etupinta
ol = cube(OL_CX - OL_L / 2, OL_CX + OL_L / 2, OL_Y0, OL_Y0 + OL_W, ol_z - 1.6, ol_z)
ol += cube(OL_CX - OL_GLASS_L / 2, OL_CX + OL_GLASS_L / 2, OL_Y0 + OL_VIS_Y0, OL_Y0 + OL_GLASS_Y1, ol_z, IH)
ol += cube(OL_CX - 5.1, OL_CX + 5.1, OL_Y0, OL_Y0 + 2.54, ol_z - 1.6 - 8.5, ol_z - 1.6)   # piikkirima
pn = cube(PN_CX - PN_L / 2, PN_CX + PN_L / 2, PN_CY - PN_W / 2, PN_CY + PN_W / 2, IH - PN_DEPTH - 1.6, IH - PN_DEPTH)
box = cyl(BOX_X, BOX_Y, 0.05, 0.6, 71.0) - cyl(BOX_X, BOX_Y, -1, 2, BOX_D)
for m, n in ((g, "_haamu_v2_levy"), (rel, "_haamu_v2_rele"), (lid_asennettu, "_haamu_v2_kansi_paikallaan"),
             (ol + pn, "_haamu_v2_oled"), (box, "_haamu_v2_rasia")):
    save(m.translate([WALL, WALL, FLOOR]), n)
print(f"Ulkomitat {IL + 2 * WALL:.1f} × {IW + 2 * WALL:.1f}; väliseinä y={DIV_Y + WALL:.1f}–{DIV_Y + 2 * WALL:.1f} alareunasta")
print(f"Rasian keskiö x={BOX_X + WALL:.1f} y={BOX_Y + WALL:.1f} (ulkoreunoista vasen/ala); 230 V -reikä {HV_HOLE}, anturireikä {SENS_HOLE}")
print(f"USB-C: x={USB_X + WALL:.1f} vasemmasta ulkoreunasta, z={USB_Z + FLOOR:.1f}; OLED-ikkunan keskiö x={OL_CX + WALL:.1f} y={OL_WIN_CY + WALL:.1f}")
