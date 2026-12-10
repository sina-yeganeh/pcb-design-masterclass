# 05 · LoRa + GNSS Tracker — Bring-up & Test Plan / برنامه‌ی تست

Equipment: current-limited bench supply, Li-ion cell (protected) with JST-PH, µA-capable current meter (e.g. Nordic PPK2 / Otii), oscilloscope, Tag-Connect TC2030 + ST-LINK, USB-UART (3.3 V), VNA (NanoVNA is enough at 868 MHz), spectrum analyzer (or SDR + attenuators), 868 MHz antenna, active GNSS antenna, a LoRaWAN gateway or second node.

| # | Test | Pass criterion |
|---|---|---|
| 1 | Shorts VBUS, VBAT, VSYS, +3V3 to GND | > 1 kΩ |
| 2 | Battery inserted **reversed** (bench supply 3.7 V, 50 mA limit) | < 1 mA, nothing warms up |
| 3 | Battery correct, no USB | +3V3 = 3.30 V ± 2 %, idle current before firmware < 3 mA |
| 4 | USB-C plugged, battery at 3.7 V | charge current ≈ 455 mA (CC phase), red LED on; stops at 4.20 V |
| 5 | SWD via TC2030, flash test firmware | ID read, LED blinks |
| 6 | 32 MHz XTAL: measure frequency via MCO, trim internal caps | within ± 2 ppm after trim at 25 °C |
| 7 | Stop 2 + RTC, GNSS off, accel in low-power mode | total battery current < 60 µA |
| 8 | VNA: TX port impedance (switch to TX, PA off, measure at u.FL with C32 in) | tune match for best TX power, document final values |
| 9 | Conducted TX power at u.FL, +14 dBm and +22 dBm settings | within ± 1.5 dB; current ≈ 45 mA / ≈ 120 mA |
| 10 | Harmonics at +22 dBm: 2nd (1.736 GHz), 3rd (2.6 GHz) | below −36 dBm (ETSI); tune notch L4/C25 if not |
| 11 | RX sensitivity, SF12/125 kHz, via attenuators | ≤ −135 dBm for 10 % PER |
| 12 | GNSS: cold start outdoors with active antenna | fix < 35 s, C/N0 ≥ 40 dB-Hz on strong satellites |
| 13 | GNSS hot start after GNSS_EN off for 1 h (V_BCKP kept) | fix < 3 s |
| 14 | Motion wake: LIS2DH12 INT1 at 63 mg threshold | wakes MCU from Stop 2 |
| 15 | End-to-end: position uplink via LoRaWAN every 15 min for 24 h | no missed uplinks, average current matches the budget |

<div dir="rtl">

### خلاصه‌ی فارسی
۱ تا ۴: اتصال کوتاه، تست باتری برعکس (نباید جریان بکشد)، ریل ۳٫۳ ولت و جریان شارژ ۴۵۵ میلی‌آمپر. ۵ و ۶: پروگرام با Tag-Connect و تنظیم فرکانس کریستال. ۷: جریان خواب کمتر از ۶۰ میکروآمپر. ۸ تا ۱۱: تنظیم شبکه‌ی تطبیق با VNA، توان ارسال، هارمونیک‌ها زیر −۳۶ dBm، حساسیت دریافت. ۱۲ و ۱۳: زمان گرفتن موقعیت سرد و گرم. ۱۴: بیدار شدن با حرکت. ۱۵: تست ۲۴ ساعته‌ی کامل.

</div>
