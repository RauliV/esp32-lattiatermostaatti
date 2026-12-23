# HAN-lukija

Termostaatti lukee sähkömittarin (Landis+Gyr E360) HAN-porttia samalla ESP32:lla. Verkkoyhtiö avasi portin pyynnöstä maksutta, eikä dataa ole salattu.

![Mittarin HAN-portti alta](../kuvat/33_mittarin_han_portti.jpg)

## Kytkentä

| RJ12-nasta | Merkitys | Termostaatissa |
|---|---|---|
| 1 | +5 V mittarilta | ei käytössä |
| 2 | Data Request | **+5 V** releen DC+-ruuviliittimestä |
| 3 | GND | J6 GND (LA) |
| 4 | ei käytössä | irti |
| 5 | DATA, avoin kollektori | J6 DATA (IA) → GPIO23, ylösveto 10 kΩ 3,3 V:iin |
| 6 | GND | irti |

- **Data Request tarvitsee 5 V.** Ilman sitä mittari ei lähettänyt mitään, vaikka portti oli avattu.
- Datalinja on käänteinen, joten UART-nastassa on `inverted: true`.
- Nelijohtiminen puhelinkaapeli (6P4C) riittää, koska nastoja 1 ja 6 ei tarvita. Tässä johdossa keltainen on 5, punainen 3, musta 2 ja vihreä 4. Tarkista värit omasta johdostasi mittaripäästä, koska toisessa päässä järjestys voi olla peilikuva.
- Mittarin 5 V:n lähtö antaa enintään 250 mA. Laite saa virtansa USB:stä.

![Puhelinkaapeli](../kuvat/29_puhelinkaapeli.jpg)

## Asetukset

Nopeus on 115 200 baudia (8N1), ja sanoma on DSMR 5 -muotoinen. ESPHomen `dsmr`-komponentti lukee sen sellaisenaan:

```yaml
uart:
  - id: han_uart
    rx_pin: { number: GPIO23, inverted: true }
    baud_rate: 115200
    rx_buffer_size: 2048

dsmr:
  - id: han
    uart_id: han_uart
    max_telegram_length: 2000
```

Kokonaisenergiat luetaan kentistä `energy_delivered_lux` ja `energy_returned_lux`, jotka vastaavat koodeja 1-0:1.8.0 ja 1-0:2.8.0. Sanoma tulee 10 sekunnin välein. Käyttöönotossa ei tullut tarkistussummavirheitä.
