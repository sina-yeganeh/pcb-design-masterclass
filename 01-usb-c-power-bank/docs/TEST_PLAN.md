# 01 · Power Bank — Bring-up & Test Plan / برنامه‌ی تست

Equipment: bench supply with current limit, electronic load (or 2 Ω / 10 W resistor), DMM, oscilloscope (≥ 50 MHz), thermocouple or IR camera, a 1S cell (or a bench supply set to 3.7 V **in place of the cell** for the first power-up).

> ⚠️ Never connect a real Li-ion cell until steps 1–4 pass. Use a current-limited bench supply in its place.

| # | Test | How | Pass criterion |
|---|---|---|---|
| 1 | Visual / shorts | DMM ohms between VBUS–GND, VBAT–GND, VBOOST–GND, +5V_OUT–GND | none < 1 kΩ (caps charge up, so the reading should rise) |
| 2 | USB-C sink | plug into a C-to-C charger, measure TP1 (VBUS) | 4.75–5.25 V, both plug orientations |
| 3 | Charger CC | bench supply 3.5 V, 2 A limit on J2 (as "cell"), USB-C in | ≈ 1.0 A into J2 (lower if the chip is in thermal regulation; note U1 temperature) |
| 4 | Charger CV | raise the "cell" supply to 4.15 V | current tapers, green LED at < 100 mA |
| 5 | Boost start | J2 = 3.7 V, SW1 ON, no load | TP3 = 5.14 V ± 2 %, +5V_OUT ≈ TP3 |
| 6 | Output disconnect | SW1 OFF | +5V_OUT < 0.1 V (TP3 ≈ V_BAT − 0.7 V is expected) |
| 7 | Load regulation | 0 → 2.4 A at V_IN = 3.0 / 3.7 / 4.2 V | 4.9–5.25 V at the USB-A pins |
| 8 | Ripple | scope on C13, 20 MHz BW, short ground spring | < 60 mV p-p at 2.4 A |
| 9 | Load step | 0.2 ↔ 2 A | overshoot < 250 mV, settles < 200 µs, no ringing |
| 10 | SW node | scope SW at 2 A | clean edges, ringing < 2 V above V_OUT |
| 11 | Efficiency | P_out/P_in at 1 A and 2.4 A, V_IN = 3.7 V | > 88 % at 1 A (TI curve ≈ 90–93 %) |
| 12 | Thermal | 2.4 A for 15 min at 25 °C | U3 < 85 °C, Q3 < 80 °C, L1 < 70 °C, battery path tracks < +25 °C |
| 13 | Protection – OC | slowly raise load until cut-off (with a real protected setup) | trips at 5.5–7.5 A; resets on load removal |
| 14 | Protection – OD | lower the "cell" supply | output stops ≈ 2.4–2.5 V (boost UVLO 2.5 V or DW01A) |
| 15 | DCP | USB tester / phone | phone reports "charging" at > 1 A |

<div dir="rtl">

### خلاصه‌ی فارسی
۱. قبل از وصل کردن باتری واقعی، به‌جای باتری یک منبع تغذیه‌ی محدودشده‌ی ۳٫۷ ولتی وصل کنید.
۲. اول اتصال کوتاه‌ها را با اهم‌متر چک کنید.
۳. بعد ورودی USB-C را در هر دو جهت دوشاخه امتحان کنید.
۴. جریان و ولتاژ شارژ را بسنجید: ~۱ آمپر و ۴٫۲ ولت.
۵. ولتاژ boost را بدون بار بسنجید: ۵٫۱۴ ولت.
۶. قطع خروجی را در حالت OFF چک کنید: زیر ۰٫۱ ولت.
۷. تنظیم بار، ریپل (زیر ۶۰ میلی‌ولت)، پاسخ پله، شکل موج SW، راندمان (بالای ۸۸٪) و دما را تست کنید.
۸. در پایان محافظت جریان (حدود ۶٫۵ آمپر) و دشارژ عمیق را تست کنید.

</div>
