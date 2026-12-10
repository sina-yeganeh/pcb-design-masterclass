# 03 · STM32F411 Dev Board — Bring-up & Test Plan / برنامه‌ی تست

Equipment: current-limited 5 V supply, DMM, oscilloscope (≥ 100 MHz, 10× probe), ST-LINK (or any SWD probe), USB-C cable + PC with STM32CubeProgrammer / dfu-util.

| # | Test | Pass criterion |
|---|---|---|
| 1 | Visual: QFN alignment, no bridges on 0.5 mm pins, EP soldered (X-ray or side view) | no bridges |
| 2 | Shorts: +5V, +3V3 to GND (unpowered) | > 1 kΩ (rising as caps charge) |
| 3 | Power from 5 V bench supply on header +5V, limit 100 mA | current < 40 mA after reset; D2 on |
| 4 | +3V3 at C2 | 3.30 V ± 2 % |
| 5 | VCAP1 at C11 | ≈ 1.2 V (core regulator running) |
| 6 | USB-C from a **USB-C charger** (C-to-C cable) | VBUS present → proves 5.1 kΩ CC resistors |
| 7 | SWD: connect ST-LINK to J4, read device ID | DBGMCU_IDCODE dev ID 0x431 (F411) |
| 8 | HSE: firmware enables HSE + PLL 96 MHz, MCO1 on PA8 = HSE/1 | 25.000 MHz ± 50 ppm; clean start on 10 power cycles |
| 9 | Hold BOOT0, press RST, USB to PC | "STM32 BOOTLOADER" DFU device enumerates |
| 10 | Flash blink via DFU | D3 (PC13) blinks |
| 11 | USB CDC firmware | enumerates at full speed, 1 MB transfer without errors |
| 12 | KEY (PA0) with pull-up | reads 1 released, 0 pressed |
| 13 | Header GPIO walk: toggle every header pin | each pin toggles, no neighbours affected |
| 14 | LDO temperature at 200 mA load on +3V3 (resistor 16 Ω) | U3 < 90 °C after 10 min (thermal camera / thermocouple) |
| 15 | Back-power: 5 V on header, USB cable to PC unpowered port | no voltage on VBUS side of D1 (< 0.3 V) |

<div dir="rtl">

### خلاصه‌ی فارسی
۱. بازرسی چشمی لحیم QFN و پد زیر آن. ۲. تست اتصال کوتاه ریل‌ها. ۳. روشن کردن با منبع محدود جریان (۱۰۰ میلی‌آمپر). ۴ و ۵. ولتاژ 3V3 و VCAP1 حدود ۱٫۲ ولت. ۶. تست با شارژر USB-C (اثبات مقاومت‌های CC). ۷. خواندن ID با ST-LINK. ۸. اندازه‌گیری کریستال روی MCO1 و روشن شدن مطمئن در ۱۰ بار. ۹ و ۱۰. ورود به DFU و پروگرام کردن چشمک‌زن. ۱۱. تست USB CDC. ۱۲ و ۱۳. دکمه و تک‌تک پایه‌های هدر. ۱۴. دمای LDO در بار ۲۰۰ میلی‌آمپر. ۱۵. عدم برگشت ولتاژ به پورت USB.

</div>
