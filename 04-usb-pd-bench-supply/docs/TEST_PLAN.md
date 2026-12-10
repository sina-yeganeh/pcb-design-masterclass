# 04 · USB-C PD Bench Supply — Bring-up & Test Plan / برنامه‌ی تست

Equipment: bench supply with current limit (0–24 V), USB-C PD charger ≥ 60 W + PD trigger/analyzer (optional), DMM, oscilloscope, electronic load (or power resistors), ST-LINK.

**Bring up in stages — never connect a PD charger to an unprogrammed board first.**

| # | Test | Pass criterion |
|---|---|---|
| 1 | Shorts: VBUS_C, VBUS_SYS, VBUCK, OUT_P, +3V3 to GND | > 1 kΩ |
| 2 | Bench 5 V into USB-C VBUS (via breakout), limit 100 mA | +3V3 = 3.30 V ± 2 %; I < 40 mA |
| 3 | Raise to 20 V slowly | +3V3 stable, LMR51430 SW clean, no Q1 conduction yet |
| 4 | 23 V on VBUS_C (bench) | TCPP01 FLT low, Q1 stays off (OVP ≈ 21.8 V) |
| 5 | SWD: flash firmware; DB high, Q1 on | VBUS_SYS ≈ VBUS_C − I·R_DS |
| 6 | BUCK_EN with DAC1 = 3.0 V (min) | VBUCK ≈ 1.0 V |
| 7 | Sweep DAC1 0 → 3 V | VBUCK 19.2 → 1.0 V, monotonic, matches formula ± 2 % |
| 8 | Switching waveform at SW, 20 V in, 1 V out | stable, on-time ≈ 125 ns, no skipping at 0.5 A |
| 9 | ISENSE calibration 0 / 1 / 2 / 3 A | 0.5 V/A ± 2 % (after offset trim) |
| 10 | CC: set 1.0 A, short the output through 0.1 Ω | current settles at 1.0 A, overshoot < 50 % for < 100 µs; no oscillation |
| 11 | CC → CV transitions with load steps | no ringing beyond 2 periods; tune R14/C21 if needed |
| 12 | PD with real charger: request 9, 15, 20 V | contract in < 1 s, VBUS matches, OUT LED off until key pressed |
| 13 | USB data at the same time as PD | device enumerates (CDC) while 20 V contract active |
| 14 | 12 V / 3 A for 30 min, thermal camera | U4 < 100 °C, L2 < 90 °C, shunt < 70 °C; NTC reading plausible |
| 15 | Output OFF | OUT− floats, no output current; D3 does not conduct with correct polarity |

<div dir="rtl">

### خلاصه‌ی فارسی
راه‌اندازی مرحله‌ای: اول با منبع آزمایشگاهی محدود جریان (نه شارژر PD). ۱ تا ۳: اتصال کوتاه، ریل ۳٫۳ ولت از ۵ تا ۲۰ ولت. ۴: اضافه‌ولتاژ ۲۳ ولت باید Q1 را خاموش نگه دارد. ۵ تا ۷: پروگرام، روشن کردن Q1 و باک، و جاروب DAC (خروجی ۱۹٫۲ تا ۱ ولت). ۸: شکل موج SW. ۹: کالیبره کردن جریان. ۱۰ و ۱۱: تست حلقه‌ی CC با اتصال کوتاه و پله‌ی بار. ۱۲ و ۱۳: مذاکره‌ی PD واقعی و USB هم‌زمان. ۱۴: تست حرارتی ۳۰ دقیقه در ۱۲ ولت/۳ آمپر.

</div>
