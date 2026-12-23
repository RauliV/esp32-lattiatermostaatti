# Rakennusohje, versio 2

Ohje vastaa rakennettua laitetta. Pienjännitepuoli rakennetaan ja testataan kokonaan ennen kuin 230 V:n puoleen kosketaan.

- [Osat](#osat)
- [Reikälevyn merkinnät](#reikälevyn-merkinnät)
- [Pääkortti](#pääkortti)
- [Nappipaneeli](#nappipaneeli)
- [Johdot](#johdot)
- [Tarkistus ja käynnistys](#tarkistus-ja-käynnistys)
- [Kotelo](#kotelo)

## Osat

| Osa | Määrä | Huom. |
|---|---|---|
| NodeMCU ESP-32S, 38 nastaa | 1 | Rivien väli 22,86 mm |
| Relemoduuli JQC-3FF, 5 V | 1 | Jumpperi asentoon High |
| OLED 1,3" I²C, SH1106 | 1 | Piirilevy 35,7 × 33,7 mm |
| Reikälevy 7 × 9 cm ja 3 × 7 cm | 1 + 1 | Jako 2,54 mm |
| Naarasrima 2,54 mm | 19 + 19 + 16 + 5 paikkaa | Katkaisussa yksi paikka menee hukkaan |
| Urosrima 2,54 mm | 4 + 4 | J4 ja J6 |
| Vastukset | 47 kΩ, 2 × 1 kΩ, 10 kΩ | R1, R2–R3, R4 |
| Kondensaattorit | 100 nF, 10 µF elko | C1, C2 |
| Painike 6 × 6 mm, korkeus 5,0 mm | 4 | |
| LED 3 mm | vihreä ja punainen | |
| Uppokantaruuvit | 4 × M2,5×5, 4 × M2,5×6, 4 × M1,7×6, 4 × M3×10–12 | Näyttö, kortti, paneeli, kansi |
| Dupont-johdot, tinattu kuparilanka, pääteholkit 1,0 mm² | | |
| Lattia-anturi | 1 | Enston NTC 47 kΩ / 25 °C |

Vastus R4 ja liitin J6 tarvitaan vain HAN-lukijaan.

## Reikälevyn merkinnät

Paikka ilmoitetaan levyyn painetuilla kirjaimilla: ensin rivi (A–Z, A'–E'), sitten sarake (A–Z). Esimerkiksi **CS** on rivi C ja sarake S. Komponenttipuolelta katsottuna rivi A on ylhäällä ja sarake A vasemmalla. Juotospuolelta katsottuna sarake Z on vasemmalla.

![Reikälevy](../kaaviot/ESP32_termostaatti_v2_reikalevy.png)

## Pääkortti

### 1. ESP32:n kanta

Naarasrimat (2 × 19) tulevat sarakkeisiin **J ja S**, riveille **C–U**. ESP32 painetaan kantaan **moduuli ylöspäin** ja USB rivin A suuntaan. Tarkistus: CS = 5V, US = 3V3, CJ = CLK ja UJ = GND.

Kortin 5V-nastan viereen painettua GND-nastaa ei saa käyttää, koska se ei ole maa.

### 2. Hyppylangat (eristetty lanka, komponenttipuoli)

- **YO → YU**: GPIO25 releelle
- **UT → AT**: 3,3 V näytölle

### 3. Komponentit

| Osa | Paikka |
|---|---|
| R1 47 kΩ | WR–WQ, pystyyn |
| C1 100 nF | XR–XQ |
| C2 10 µF | plus A'Q, miinus A'R |
| R2 ja R3 1 kΩ | VL–ZL ja VK–ZK |
| R4 10 kΩ | AE–EE |

### 4. Liittimet

| Liitin | Nastat | Paikat |
|---|---|---|
| J1 rele | DC+ · DC− · IN | B'Y · B'W · B'U |
| J2 anturi | NTC · NTC | B'S · B'Q |
| J3 napit | TAKAISIN · OK · ALAS · YLÖS · GND | JY · KY · LY · MY · NY |
| J4 OLED | 3V3 · GND · SDA · SCL | AA · BA · CA · DA |
| J5 LEDit | vihreä · punainen · GND | B'L · B'K · B'J |
| J6 HAN | DATA · – · – · GND | IA · JA · KA · LA |

J1, J2 ja J5 ovat yksi 16 paikan naarasrima (B'Y–B'J). Vedä siitä pois jalat paikoista X, V, T, R, P, O, N ja M. Paikkojen X ja R kautta kulkee maajohdin, joten niiden on pakko lähteä.

### 5. Juotospuolen johtimet

| Verkko | Reitti |
|---|---|
| 5 V | CS → CZ → B'Z → B'Y |
| 3,3 V | US → UT · US → B'S · AT → AA |
| GND, kisko | D'X → D'J |
| GND, haarat | NY → NX → D'X · B'W → D'W · WR → D'R · UJ → D'J · B'J → D'J · OJ → OI → BI → BA |
| SDA | PJ → PG → CG → CA |
| SCL | SJ → SF → DF → DA |
| TAKAISIN (13) | GS → GY → JY |
| OK (27) | KS → KY |
| ALAS (33) | NS → NU → LU → LY |
| YLÖS (32) | OS → OW → MW → MY |
| GPIO25 | MS → MO → YO · YU → B'U |
| GPIO34 | QS → QQ → B'Q |
| LED vihreä | JJ → JL → VL · ZL → B'L |
| LED punainen | KJ → KK → VK · ZK → B'K |
| HAN-data | TJ → TE → IE → IA · EE → IE |
| HAN GND | D'J → D'B → LB → LA |

Juota jokainen mutka ja liitoskohta sekä suorilla osuuksilla joka toinen tai kolmas reikä. Varmista varsinkin GND-kiskon jatkoskohdat: tässä laitteessa yksi niistä jäi irti, ja napit, anturi ja rele oireilivat yhtä aikaa.

## Nappipaneeli

Levy on kokonainen 3 × 7 cm, ja paikat luetaan sen omista merkinnöistä (A–X, 01–10).

![Nappipaneeli](../kaaviot/ESP32_termostaatti_v2_paneeli.png)

- **Napit** riveille 04 ja 07: TAKAISIN D–F, ALAS I–K, YLÖS N–P, OK S–U.
- **LEDit:** vihreä sarakkeeseen B ja punainen sarakkeeseen W, pitkä jalka riville 05. Kärki tulee 10,4 mm levyn pinnasta.
- **GND-kisko** riville 09 sarakkeiden B–W väliin.

Rakennettu paneeli poikkeaa kuvasta. Kytkentä on sama, mutta GND on juotettu nappien jalkoihin **D07, I07, N07 ja S07** ja signaalit lähtevät jaloista **F04, K04, P04 ja U04**. Johdot on juotettu suoraan viereisiin reikiin:

| Paneeli | Pääkortti | Johdon väri |
|---|---|---|
| F03 | J3 TAKAISIN (JY) | keltainen |
| U03 | J3 OK (KY) | valkoinen |
| K03 | J3 ALAS (LY) | oranssi |
| P03 | J3 YLÖS (MY) | sininen |
| GND-kiskon pää | J3 GND (NY) | harmaa |
| B04 | J5 vihreä (B'L) | vihreä |
| W04 | J5 punainen (B'K) | punainen |

## Johdot

- **Näyttö:** moduulin järjestys on VDD · GND · SCK · SDA ja kortin 3V3 · GND · SDA · SCL. Kaapelin **kaksi viimeistä johtoa menevät ristiin**.
- **Rele:** DC+ → B'Y, DC− → B'W, IN → B'U.
- **Anturi:** B'S ja B'Q. Napaisuudella ei ole väliä.
- **HAN:** katso [HAN-lukija](han-lukija.md).

## Tarkistus ja käynnistys

Ennen virtaa, ESP32 irti kannasta:

1. 5 V (CS) ja GND eivät ole yhteydessä.
2. 3,3 V (US) ja GND eivät ole yhteydessä.
3. Jokainen taulukon verkko johtaa päästä päähän, eivätkä vierekkäiset verkot ole yhteydessä toisiinsa.
4. GPIO34:n (QS) ja GND:n väli on noin 47 kΩ.

Sen jälkeen pelkällä USB-virralla:

1. B'Y–GND on noin 5 V ja AA–BA noin 3,3 V.
2. Asenna ohjelma USB:n kautta.
3. Kytke näyttö, napit ja anturi. Ilman anturia näytössä lukee "VIKA: anturi" ja rele pysyy auki.
4. Kytke relemoduulin ohjauspuoli. Releen pitää naksahtaa, kun lämmitys menee päälle. Se päästää aikaisintaan viiden minuutin kuluttua, koska lyhin käyntiaika on 300 s.

LEDien merkitys:

| LED | Palaa | Vilkkuu |
|---|---|---|
| Vihreä | yhteys Home Assistantiin | vain Wi-Fi-yhteys |
| Punainen | rele vetää | anturivika tai ylilämpö |

## Kotelo

![Kansi edestä](../kaaviot/termostaatti_kotelo_v2_kansi_edesta.png)

- Tulosteet: `kotelo_v2_pohja.stl`, `kotelo_v2_kansi.stl` ja `kotelo_v2_napit.stl`. Käytössä oli 0,6 mm:n suutin, 0,15 mm:n kerros, 4 seinämää ja PLA, ilman tukia.
- 230 V -lokero tulee ylös ja USB alas. Rele on väliseinän aukossa niin, että kuormaliittimet jäävät 230 V -lokeroon ja ohjausliittimet pienjännitepuolelle.
- Pohjan rei'istä Ø14 on kuormajohdoille ja Ø8 anturille. Kuormajohdoille on nippusideankkuri.
- **Kiinnitä pohja seinään ennen pääkorttia**, koska kortti peittää alemman ruuvinreiän.
- Näytön ruuvit saavat olla enintään M2,5×5. Pidemmät painavat jäljen kannen etupintaan.
- Jos näytön kuva on ylösalaisin, vaihda ohjelmasta `rotation`.
