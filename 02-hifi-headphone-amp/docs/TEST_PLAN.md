# 02 · Headphone Amp — Bring-up & Test Plan / برنامه‌ی تست

Equipment: USB-C PD charger (≥ 1.5 A) or bench 5 V supply, DMM, oscilloscope, audio analyzer or a good USB sound card + REW/ARTA, 33 Ω / 300 Ω dummy loads.

| # | Test | Pass criterion |
|---|---|---|
| 1 | Shorts: +5V_IN, ±9V_RAW, ±7V5 to GND | > 1 kΩ (rising as caps charge) |
| 2 | Power up via a current-limited 5 V (300 mA) **without load** | input current < 120 mA |
| 3 | TPS65130 outputs (C6, C8) | +9.1 V / −9.1 V ± 3 % |
| 4 | LDO outputs (C13, C16) | +7.50 V / −7.50 V ± 2 % |
| 5 | Rail ripple at C13/C16, 20 MHz BW | < 1 mV p-p (expect µV level) |
| 6 | Switching frequency at SWP/SWN | ≈ 1.38 MHz, no skipping at no load (forced PWM) |
| 7 | Relay | clicks 0.5–1.5 s after power-up; opens immediately on unplug |
| 8 | DC offset at PHONES (no input, vol min) | < 15 mV |
| 9 | Gain | 1 kHz, 100 mV in, vol max: 290–300 mV at 33 Ω load |
| 10 | Frequency response | ±0.3 dB, 20 Hz–20 kHz |
| 11 | Max output | ≥ 4 V_RMS into 300 Ω, ≥ 0.5 W into 33 Ω before clipping |
| 12 | Noise | output noise, vol min, A-weighted < 10 µV_RMS |
| 13 | THD+N | < 0.005 % at 1 kHz, 1 V_RMS, 300 Ω |
| 14 | Channel separation | > 80 dB at 1 kHz |
| 15 | Thermal | BUF634A < 70 °C after 10 min at max sine into 33 Ω |

<div dir="rtl">

### خلاصه
۱. اول بدون بار و با منبع محدودشده‌ی ۳۰۰ میلی‌آمپری روشن کنید.
۲. ریل‌های ±۹ و ±۷٫۵ ولت را اندازه بگیرید و ریپل آن‌ها را چک کنید (زیر ۱ میلی‌ولت).
۳. زمان وصل شدن رله را چک کنید.
۴. آفست DC را بسنجید (زیر ۱۵ میلی‌ولت).
۵. با کارت صدا و نرم‌افزار REW این موارد را اندازه بگیرید: بهره، پاسخ فرکانسی، نویز، THD و جدایی کانال‌ها.

</div>
