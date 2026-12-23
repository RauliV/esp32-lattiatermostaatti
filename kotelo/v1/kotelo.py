"""ESP32-lattiatermostaatin kokeilukotelo (16.12.2026).

Kaksi lokeroa väliseinällä:
  230 V (vasen): kaapeliaukot vasemmassa seinässä, nippusideankkurit, Wago-tila, relemoduulin kuormaliittimet.
  Pienjännite (oikea): relemoduulin ohjauspää, ESP32 kahdella pilarilla (Dupont-johdot alta), USB-C oikeasta seinästä,
  anturijohdon aukko etuseinässä.
Relemoduulin tornit sopivat punaiseen 1-kanavaiseen (reikäväli 44,5 x 20,5) ja 2-kanavaiseen (44,5 x 35,5).
Mitat ovat oletuksia (myyjien tiedot), tarkistetaan ennen lopullista tulostusta. Ajo: python kotelo.py -> kotelo_pohja.stl, kotelo_kansi.stl
"""
import math, os, struct
import numpy as np
from manifold3d import Manifold

SEG = 48
WALL, FLOOR, LID = 2.4, 2.4, 2.4
IL, IW, IH = 140.0, 88.0, 42.0          # sisämitat x, y, z
# relemoduuli (moduulin vasen alakulma)
MX, MY = 26.0, 4.0
STAND_H, STAND_D, PILOT = 5.0, 6.5, 2.6
HOLES_X = (2.75, 47.25)
HOLES_Y = (2.75, 23.25, 38.25)          # 1-kanava: 2.75 + 23.25, 2-kanava: 2.75 + 38.25
DIV_X = MX + 31.0                       # väliseinä releiden ja optojen välissä
DIV_NOTCH_Z = 23.0                      # aukko moduulille väliseinän alla
# ESP32
ESP_Y0, ESP_W = 56.5, 28.5              # levyn reunat y
ESP_Z = 28.0                            # pilarien yläpinta (levyn alapinta); tilaa Dupont-holkeille + taivutukselle
USB_W, USB_H = 13.0, 8.0


def cube(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, z1, d, d2=None):
    return Manifold.cylinder(z1 - z0, d / 2, (d2 if d2 else d) / 2, SEG).translate([x, y, z0])


def cyl_x(x0, x1, y, z, d):
    return Manifold.cylinder(x1 - x0, d / 2, d / 2, SEG).rotate([0, 90, 0]).translate([x0, y, z])


def cyl_y(y0, y1, x, z, d):
    return Manifold.cylinder(y1 - y0, d / 2, d / 2, SEG).rotate([-90, 0, 0]).translate([x, y0, z])


def slot_x(x0, x1, y, z, w, h):  # pyöreäpäinen aukko seinän läpi x-suunnassa, leveys y, korkeus z
    r = min(w, h) / 2
    a = cyl_x(x0, x1, y - (w / 2 - r), z - (h / 2 - r), 2 * r) if w >= h else None
    if w >= h:
        b = cyl_x(x0, x1, y + (w / 2 - r), z, 2 * r)
        a = cyl_x(x0, x1, y - (w / 2 - r), z, 2 * r)
        return Manifold.hull(a + b)
    return cyl_x(x0, x1, y, z, w)


CORNERS = [(3.5, 3.5), (IL - 3.5, 3.5), (3.5, IW - 3.5), (IL - 3.5, IW - 3.5)]

# ---------------- pohja ----------------
body = cube(-WALL, IL + WALL, -WALL, IW + WALL, -FLOOR, IH) - cube(0, IL, 0, IW, 0, IH + 1)

# kannen ruuvitornit nurkissa
for (x, y) in CORNERS:
    body += cyl(x, y, 0, IH, 7.0)
    body -= cyl(x, y, IH - 14, IH + 1, PILOT)

# relemoduulin tornit
for hx in HOLES_X:
    for hy in HOLES_Y:
        body += cyl(MX + hx, MY + hy, 0, STAND_H, STAND_D)
        body -= cyl(MX + hx, MY + hy, -1.0, STAND_H + 1, PILOT)

# väliseinä, aukko moduulille alhaalla, yläreuna 3,5 mm kannen alapuolella (kannen ripa jatkaa)
div = cube(DIV_X, DIV_X + WALL, 0, IW, 0, IH - 3.5)
div -= cube(DIV_X - 1, DIV_X + WALL + 1, MY - 1.5, MY + 47.5, -1, DIV_NOTCH_Z)
body += div

# kaapeliaukot vasemmassa seinässä (syöttö ja lattiakaapeli) + nippusideankkurit
for cy in (20.0, 68.0):
    body -= cyl_x(-WALL - 1, 1, cy, 14.0, 13.0)
    anc = cube(5, 13, cy - 5, cy + 5, 0, 5) - cube(7, 11, cy - 6, cy + 6, 1.0, 3.2)
    body += anc

# ESP32-pilarit (keskellä levyn alla, pinnirivit jäävät vapaiksi)
pyc = ESP_Y0 + ESP_W / 2
for (x0, x1) in ((89.0, 95.0), (IL - 7.0, IL)):
    body += cube(x0, x1, pyc - 10, pyc + 10, 0, ESP_Z)
    # sivuohjaimet levyn reunoille
    body += cube(x0, x1, ESP_Y0 - 1.9, ESP_Y0 - 0.4, ESP_Z - 0.01, ESP_Z + 3)
    body += cube(x0, x1, ESP_Y0 + ESP_W + 0.4, ESP_Y0 + ESP_W + 1.9, ESP_Z - 0.01, ESP_Z + 3)
    body += cube(x0, x1, ESP_Y0 - 1.9, pyc - 10 + 0.01, 0, ESP_Z)    # ohjaimen tuki pilariin
    body += cube(x0, x1, pyc + 10 - 0.01, ESP_Y0 + ESP_W + 1.9, 0, ESP_Z)
# Dupont-tila pinnirivien alla: poistetaan tuet pinnien kohdalta (y = reuna +0..+3,2)
for (x0, x1) in ((89.0, 95.0), (IL - 7.0, IL)):
    body -= cube(x0 - 1, x1 + 1, ESP_Y0 - 0.4, ESP_Y0 + 3.4, -0.01, ESP_Z + 0.01)
    body -= cube(x0 - 1, x1 + 1, ESP_Y0 + ESP_W - 3.4, ESP_Y0 + ESP_W + 0.4, -0.01, ESP_Z + 0.01)
    body += cube(x0, x1, ESP_Y0 - 1.9, ESP_Y0 - 0.4, 0, ESP_Z + 3)
    body += cube(x0, x1, ESP_Y0 + ESP_W + 0.4, ESP_Y0 + ESP_W + 1.9, 0, ESP_Z + 3)

# USB-C oikeaan seinään
usb_z = ESP_Z + 1.6 + 1.6
body -= slot_x(IL - 1, IL + WALL + 1, pyc, usb_z, USB_W, USB_H)

# anturijohdon aukko etuseinässä (pienjännitepuoli)
body -= cyl_y(-WALL - 1, 1, 120.0, 8.0, 6.0)

# seinäkiinnitysreiät pohjassa, kartioupotus sisäpuolelta
for (x, y) in ((14.0, 44.0), (110.0, 28.0)):
    body -= cyl(x, y, -FLOOR - 1, 1, 4.5)
    body -= cyl(x, y, -2.25, 0.01, 4.5, 9.0)

# ---------------- kansi (tulostetaan ulkopinta alaspäin, z=0 on kannen ulkopinta) ----------------
lid = cube(-WALL, IL + WALL, -WALL, IW + WALL, 0, LID)
lip = cube(0.3, IL - 0.3, 0.3, IW - 0.3, LID, LID + 3.0) - cube(1.9, IL - 1.9, 1.9, IW - 1.9, LID - 1, LID + 4)
for (x, y) in CORNERS:
    lip -= cyl(x, y, LID - 1, LID + 4, 7.0 + 1.0)
lid += lip
# ripa väliseinän päälle (pohjan väliseinä IH-3.5; ripa ulottuu 0,3 mm päähän)
rib_y = (IW - 0.3 - 0.01, 0.3 + 0.01)
lid += cube(DIV_X, DIV_X + WALL, 2.0, IW - 2.0, LID - 0.01, LID + 3.5 - 0.3)
# ESP32:n painotappi: kannen sisäpinnasta (z=IH pohjassa) alas 1 mm moduulin kuoren yläpuolelle
esp_top = ESP_Z + 1.6 + 3.2
post_len = IH - esp_top - 1.0
lid += cyl(96.0, pyc, LID - 0.01, LID + post_len, 5.0)
# ruuvinreiät + kartioupotus ulkopinnasta
for (x, y) in CORNERS:
    lid -= cyl(x, y, -1, LID + 1, 3.4)
    lid -= cyl(x, y, -0.01, 1.7, 6.8, 3.4)
# peilataan x:n suhteen, jotta kansi on oikein päin kun se käännetään pohjan päälle
lid = lid.mirror([1, 0, 0]).translate([IL, 0, 0])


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
    print(f"{name}: {m.volume()/1000:.1f} cm3 (~{m.volume()/1000*1.24:.0f} g PLA täytenä), "
          f"mitat {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm, kolmioita {len(T)}")


save(body.translate([WALL, WALL, FLOOR]), "kotelo_pohja")
# esikatselun haamut: 2-kanavainen relemoduuli (50 x 41) ja ESP32 DevKit (51,5 x 28,5)
rel = cube(MX, MX + 50, MY, MY + 41, STAND_H, STAND_H + 1.6) + cube(MX + 9, MX + 31, MY + 2, MY + 39, STAND_H + 1.6, STAND_H + 17)
rel += cube(MX + 0.5, MX + 8, MY + 5, MY + 36, STAND_H + 1.6, STAND_H + 11)
esp = cube(IL - 52.0, IL - 0.5, ESP_Y0, ESP_Y0 + ESP_W, ESP_Z, ESP_Z + 1.6) + cube(IL - 52.0, IL - 34.0, ESP_Y0 + 1.5, ESP_Y0 + ESP_W - 1.5, ESP_Z + 1.6, ESP_Z + 4.8)
for yy in (ESP_Y0 + 1.55, ESP_Y0 + ESP_W - 1.55):
    esp += cube(IL - 50.0, IL - 3.0, yy - 1.27, yy + 1.27, ESP_Z - 16.5, ESP_Z)
save(rel.translate([WALL, WALL, FLOOR]), "_haamu_rele")
save(esp.translate([WALL, WALL, FLOOR]), "_haamu_esp")
save(lid, "kotelo_kansi")
