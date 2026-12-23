# ESP32-lattiatermostaatti

Itse rakennettu termostaatti sähköiselle lattialämmitykselle: ESP32, ESPHome, OLED-näyttö, reikälevylle juotettu kortti ja 3D-tulostettu kotelo. Sama laite lukee myös sähkömittarin HAN-porttia ja välittää kulutuksen Home Assistantiin.

*DIY floor-heating thermostat built on an ESP32 with ESPHome: OLED menu, hand-wired perfboard, parametric 3D-printed enclosure and a smart-meter (HAN/P1) reader in the same device. The control loop runs on the ESP32, so heating keeps working without Wi-Fi or Home Assistant. Documentation is in Finnish.*

| Käytössä eteisessä | Säätö ja valikko |
|---|---|
| <img src="kuvat/38_valmis_seinalla.jpg" width="300" alt="Valmis termostaatti seinällä"> | <img src="kuvat/kaytto.webp" width="440" alt="Tavoitteen säätö ja valikon selaus napeilla"> |

Sama tarkempana: [lataa video](kuvat/kaytto.mp4?raw=true) (28 s, 2,5 Mt, ei ääntä). Nappi herättää näytön lepotilasta, tavoite nousee 26,0 → 26,5 °C, rele kytkeytyy ja punainen LED kirkastuu.

| Kotelo ja kansi | Avattu pohja |
|---|---|
| ![Kotelon malli edestä](kuvat/kotelo_v2_kansi_paikallaan.png) | ![Kotelon pohja, reikälevy ja rele](kuvat/kotelo_v2_pohja.png) |

![Näytön näkymät](kuvat/nayton_nakymat.png)

## Tausta

Makuuhuoneen lattiatermostaatin (Ensto ECO10F) rele hajosi. Uuden ostamisen sijaan rakensin oman, jota voi ohjata Home Assistantista. Kokeiluversio (v1) valmistui 16.12.2026 varaston osista, ja reikälevylle rakennettu v2 otettiin käyttöön eteisessä 22.12.2026.

## Ominaisuudet

- **Säätö laitteessa itsessään.** Home Assistant vain muuttaa tavoitetta, joten yhteyskatko ei jätä lämmitystä päälle eikä pois.
- **Turvarajat ohjelmassa.** Anturin katkos, oikosulku tai yli 28,5 °C:n lattia avaa releen ja sammuttaa termostaatin. Tavoitteen yläraja on 27 °C.
- **Paikallinen käyttö.** Neljä nappia, valikko, 1,3" OLED ja kaksi himmennettävää LEDiä. Käyttämättömänä näyttö himmenee ja kuva liikkuu hitaasti, jottei OLED pala kiinni.
- **HAN-lukija.** Teho, virta ja jännite vaiheittain sekä otto- ja syöttöenergia Landis+Gyr E360 -mittarista 10 sekunnin välein.
- **Profiilit** Koti, Ylijäämä ja Poissa. Ylijäämä on varattu aurinkosähkön varaamiseen lattiaan. Automaatiota sille ei ole vielä tehty.

## Rakenne

| Osa | Toteutus |
|---|---|
| Ohjain | NodeMCU ESP-32S (38 nastaa, USB-C) naarasrimoissa |
| Rele | 1-kanavainen JQC-3FF-moduuli, optoerotin, laukaisu HIGH-tasolla |
| Lattia-anturi | Enston NTC 47 kΩ / 25 °C, jakovastus 47 kΩ, suodatus 100 nF + 10 µF |
| Näyttö | 1,3" OLED 128 × 64, SH1106, I²C |
| Kortti | Reikälevy 7 × 9 cm, nappipaneeli 3 × 7 cm |
| Kotelo | 84,8 × 156,4 × 52,4 mm, 230 V ja pienjännite eri lokeroissa |
| Virta | 5 V USB-C |

![Kytkentäkaavio](kaaviot/ESP32_termostaatti_v2_kytkenta.png)

## Kansiot

| Kansio | Sisältö |
|---|---|
| [`docs/rakennusohje.md`](docs/rakennusohje.md) | Osat, reikälevyn paikat ja johdotus, nappipaneeli, tarkistusmittaukset ja kotelointi |
| [`docs/rakennusloki.md`](docs/rakennusloki.md) | Projektin kulku kuvina, viat ja niiden ratkaisut |
| [`docs/han-lukija.md`](docs/han-lukija.md) | Sähkömittarin liitäntä ja asetukset |
| [`firmware/`](firmware/) | ESPHome-määritykset (v2 ja v1), fontit ja muokattu valikkokomponentti |
| [`kotelo/`](kotelo/) | Kotelon Python-generaattori ja STL-mallit |
| [`kaaviot/`](kaaviot/) | Kytkentäkaavio, reikälevy ja nappipaneeli (SVG, PNG ja generaattorit) |

## Käyttöönotto

```bash
cd firmware
cp secrets.esimerkki.yaml secrets.yaml      # täytä Wi-Fi ja API-avain
cp "/System/Library/Fonts/Supplemental/Arial Bold.ttf" fontit/   # macOS
esphome run lattiatermostaatti_v2.yaml
```

Ensimmäinen asennus tehdään USB:llä, seuraavat verkon kautta. Käytetty ESPHome-versio on 2026.12.0. Kansiossa `firmware/komponentit` on muokattu kopio ESPHomen `graphical_display_menu`-komponentista, joten se kannattaa tarkistaa ESPHomen päivityksen jälkeen.

Kotelon mallit saa muutettua ja tuotettua uudelleen (tarvitsee paketit `numpy` ja `manifold3d`):

```bash
python kotelo/kotelo_v2.py
```

## Mitattuja tuloksia

| Mittaus | Tulos |
|---|---|
| Anturilukeman hajonta ennen suodatuksen korjausta ja sen jälkeen (v1) | 0,40 °C → 0,04 °C |
| Makuuhuoneen lattian lämpeneminen, kaapeli 43,5 Ω eli noin 1,2 kW | noin 1,0 °C/h |
| Jäähtyminen yöllä | noin 0,1 °C/h |
| Eteisen kaapelin teho, mitattu HAN-lukijalla | noin 0,20 kW / 0,85 A |

![Lämpötilan seuranta ensimmäisenä yönä](kuvat/lampotilan_seuranta_yo.png)

## Tila ja seuraava versio

v2 on käytössä. Rakentamisen aikana löytyi parannettavaa, jota julkaistuissa malleissa ei ole vielä korjattu:

- Pääkortti peittää toisen seinäruuvin reiän, joten pohja on kiinnitettävä seinään ennen korttia.
- USB-aukkoa piti suurentaa käsin noin 10 mm.
- HAN-johdolle ei ole mallissa omaa reikää.
- Napinhattujen varret ovat 0,3–0,5 mm liian pitkät.
- v3:een on suunnitteilla valaistut napit ja itse jyrsitty piirilevy.

## 230 V

Laite on harrasteprojekti, jota ei ole testattu eikä hyväksytty sähkölaitteena. Kotelo on tulostettu PLA:sta, joka ei ole palosuojattua, ja turvarajat ovat ohjelmassa: jos releen kosketin hitsautuu kiinni, ohjelma ei saa kuormaa pois. Kaavioissa näkyvä `GPIO26` on varattu tätä varten erilliselle turvareleelle, jota ei ole rakennettu. Kiinteän asennuksen sähkötyöt kuuluvat Suomessa sähköalan ammattilaiselle.

## Lisenssit

Projektin oma koodi, mallit, kaaviot ja ohjeet: [MIT](LICENSE). Poikkeukset:

- `firmware/komponentit/graphical_display_menu` pohjautuu ESPHomeen: C++-koodi GPLv3, Python-koodi MIT ([lisenssi](firmware/komponentit/LICENSE-ESPHome)).
- `helvB10.bdf` ja `helvB12.bdf`: Adobe Systems ja Digital Equipment Corporation, lupateksti tiedostojen alussa.
