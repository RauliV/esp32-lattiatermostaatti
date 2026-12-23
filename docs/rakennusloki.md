# Rakennusloki

Projektin kulku 16.–23.12.2026.

## 16.12. Lähtötilanne ja kokeiluversio

Vanhan termostaatin rele hajosi. Kaapeli (43,5 Ω) ja lattia-anturi mitattiin ehjiksi, joten vain termostaatti piti korvata.

<img src="../kuvat/01_vanha_termostaatti.jpg" width="32%" alt="Vanha Ensto-termostaatti"> <img src="../kuvat/02_relemoduuli.jpg" width="32%" alt="Relemoduuli JQC-3FF"> <img src="../kuvat/03_esp32_pohja.jpg" width="32%" alt="ESP32-kortin pohja">

Ensimmäinen versio tehtiin varaston osista: ESP32, relemoduuli, 47 kΩ:n vastus ja 100 nF:n kondensaattori.

**Kortin GND-merkintä on väärä.** Käytetyn ESP-32S-kortin 5V-nastan vieressä lukee GND, mutta nasta ei ole maissa. Todennäköisesti se on flash-muistin CMD (GPIO11). Anturi näytti sen kautta yli 100 °C:n lukemaa.

## 17.12. Ensimmäinen yö

![Lämpötilan seuranta](../kuvat/lampotilan_seuranta_yo.png)

Lukema aaltoili puoli astetta noin minuutin jaksoissa. Selitys on todennäköisesti verkkojännitteen 50 Hz:n häiriö, joka laskostui hitaaksi aalloksi, kun anturia luettiin kerran sekunnissa. Lukuväliksi vaihdettiin 33 ms ja lukemista otetaan 30 näytteen keskiarvo. Hajonta pieneni kymmenesosaan, 0,40 → 0,04 °C.

## 18.12. Versio 2: osat, kansi ja nappipaneeli

<img src="../kuvat/04_osat_ja_mitat.jpg" width="32%" alt="Reikälevyt, ESP32 ja näyttö"> <img src="../kuvat/05_oled_takaa.jpg" width="32%" alt="OLED-moduuli takaa"> <img src="../kuvat/08_nappilevyn_mitta.jpg" width="32%" alt="Nappilevyn mittaus">

Näytöksi suunniteltiin ensin 20 × 4 merkin LCD:tä. Se vaihtui 1,3" OLEDiin, joka toimii 3,3 voltilla, joten I²C-väylään ei tarvita tasonmuunnosta.

Kannesta tulostettiin ensin koepala, jolla sovitettiin näyttö ja napit.

<img src="../kuvat/06_koepala_sisalta.jpg" width="48%" alt="Koepala sisältä"> <img src="../kuvat/07_koepala_edesta.jpg" width="48%" alt="Koepala edestä">

<img src="../kuvat/09_ledit_ja_napit.jpg" width="32%" alt="LEDit ja painikkeet"> <img src="../kuvat/10_nappipaneeli_sovitus.jpg" width="32%" alt="Nappipaneelin sovitus"> <img src="../kuvat/13_nappipaneeli_juotospuoli.jpg" width="32%" alt="Nappipaneelin juotospuoli">

Yksi punainen LED hajosi juotettaessa. Vanhan LEDin jalat katkaistiin ja uusi juotettiin tynkiin, jolloin levyn padeja ei tarvinnut lämmittää uudelleen.

<img src="../kuvat/11_v1_kotelossa.jpg" width="48%" alt="Versio 1 kotelossaan"> <img src="../kuvat/12_kannen_sovitus.jpg" width="48%" alt="Kannen sovitus seinälle">

Kun kantta sovitettiin seinälle, kotelo muutettiin pystymalliksi: 230 V -lokero ylös ja näyttö alas.

## 19.12. Johdot ja työkalut

<img src="../kuvat/14_naarasrimat.jpg" width="32%" alt="Naarasrimat"> <img src="../kuvat/15_kolvin_karjet.jpg" width="32%" alt="Kolvin kärjet"> <img src="../kuvat/16_releen_johdot.jpg" width="32%" alt="Releen johdot pääteholkeilla">

Releen kuormajohdot ovat monisäikeistä, ja niiden päissä on 1,0 mm²:n pääteholkit.

## 20.12. Pääkortti

<img src="../kuvat/17_rele_pohjassa.jpg" width="32%" alt="Rele kotelon pohjassa"> <img src="../kuvat/18_rimat_katkaistu.jpg" width="32%" alt="Katkaistut rimat"> <img src="../kuvat/19_esp_pohja_ylospain.jpg" width="32%" alt="ESP32 pohja ylöspäin">

**Johdotuskuva oli peilikuva.** Nastajärjestys oli luettu kortin pohjasta, mutta kannassa ESP32 on moduuli ylöspäin. Virhe huomattiin ennen juottamista. Levy käännettiin toisin päin, joten reititys kelpasi sellaisenaan, ja paikat merkittiin sen jälkeen levyyn painetuilla kirjaimilla.

<img src="../kuvat/20_esp_moduuli_ylospain.jpg" width="32%" alt="ESP32 moduuli ylöspäin"> <img src="../kuvat/21_kannan_juotokset.jpg" width="32%" alt="Kannan juotokset"> <img src="../kuvat/22_kanta_ja_hyppylanka.jpg" width="32%" alt="Kanta ja hyppylanka">

<img src="../kuvat/23_komponentit.jpg" width="32%" alt="Vastukset ja kondensaattorit"> <img src="../kuvat/24_komponenttipuoli.jpg" width="32%" alt="Komponenttipuoli"> <img src="../kuvat/25_juotospuoli_kesken.jpg" width="32%" alt="Juotospuoli kesken">

## 21.12. Käynnistys ja vianhaku

<img src="../kuvat/26_juotospuoli_valmis.jpg" width="32%" alt="Valmis juotospuoli"> <img src="../kuvat/27_ensikaynnistys.jpg" width="32%" alt="Näyttö ensimmäisen kerran päällä"> <img src="../kuvat/28_usb_aukko.jpg" width="32%" alt="Suurennettu USB-aukko">

| Oire | Syy | Korjaus |
|---|---|---|
| Näyttö ei vastannut | Moduulin nastat ovat SCK, SDA ja kortin SDA, SCL | Kaapelin kaksi viimeistä johtoa ristiin |
| Napit eivät toimineet, anturin lukema ryömi 6–60 kΩ:n välillä ja rele kosketteli | Maakiskon jatkoskohta oli irti | Juotos uudelleen |
| Näytön alaosassa joka toinen rivi oli himmeä | Viallinen OLED-moduuli | Moduulin vaihto 22.12. |
| Pienet tekstit olivat epäselviä | Arial 11 px ei toimi 1-bittisellä näytöllä | Pikselifontti `helvB10.bdf` |
| Näyttö ei sammunut käynnistyksen jälkeen | Ajastin käynnistyi vain napista | Ajastin käyntiin myös käynnistyksessä |

HAN-johtoa varten avattiin vanha puhelinhaaroitin ja selvitettiin sen kontaktien järjestys.

<img src="../kuvat/30_puhelinhaaroitin.jpg" width="32%" alt="Avattu puhelinhaaroitin"> <img src="../kuvat/31_haaroittimen_liitin.jpg" width="32%" alt="Haaroittimen liitin"> <img src="../kuvat/32_liittimen_kontaktit.jpg" width="32%" alt="Liittimen kontaktit">

## Kotelointi

<img src="../kuvat/37_kannen_johdotus.jpg" width="32%" alt="Kannen ja pääkortin väliset johdot"> <img src="../kuvat/36_kansi_ja_pohja.jpg" width="32%" alt="Kansi ja pohja vierekkäin"> <img src="../kuvat/35_kotelon_sisus.jpg" width="32%" alt="Rele ja pääkortti eri lokeroissa">

Näyttö ja nappipaneeli ovat kannessa, ja irrotettavat johdot yhdistävät ne pääkorttiin. Väliseinä erottaa releen kuormapuolen elektroniikasta, ja kuormajohdoissa on nippuside vedonpoistona.

<img src="../kuvat/34_usb_kaapeli.jpg" width="48%" alt="USB-C-kaapeli suurennetussa aukossa">

## 22.12. Käyttöönotto

Laite asennettiin eteiseen, jonka vanha termostaatti oli myös rikki. Ensimmäinen kuormakoe onnistui, ja viiden minuutin vähimmäiskäyntiaika toimi.

HAN-lukija oli aluksi mykkä. Kun mittarin Data Request -nastaan tuotiin 5 V, sanomat alkoivat tulla 10 sekunnin välein. Lue lisää: [HAN-lukija](han-lukija.md).

## 23.12. Näyttö

- Valikossa näkyy vain kokonaisia rivejä. ESPHomen oma valikko piirsi alimman rivin puolikkaana.
- Alareunassa on nappien nimet itse piirretyllä 5 × 7 pikselin fontilla.
- Lepotilan vaihtoehdot ovat Himmeä, Sammuu ja Päällä.

![Näytön näkymät](../kuvat/nayton_nakymat.png)

<img src="../kuvat/38_valmis_seinalla.jpg" width="48%" alt="Valmis termostaatti seinällä">

[Lataa video laitteen käytöstä](../kuvat/kaytto.mp4?raw=true) (28 s, 2,5 Mt)
