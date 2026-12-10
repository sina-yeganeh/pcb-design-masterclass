# 06 · Flight Controller — Bring-up & Test Plan / برنامه‌ی تست

Equipment: current-limited bench supply, multimeter, oscilloscope (≥ 100 MHz), USB-C cable, ST-Link with
Tag-Connect TC2030-NL cable, a 4-in-1 ESC + motors **without props**, an ELRS receiver, a GPS module.

## 1. Before power
1. Visual: gyro (U6), baro (U7), MCU (U4) orientation marks; no solder bridges on the LQFP pins.
2. Resistance to GND: VBAT > 10 kΩ, +5V > 1 kΩ, +3V3 > 500 Ω, +3V3_IMU > 1 kΩ. A short here is almost
   always a bridge on the LQFP or the HSOP exposed pad.

## 2. First power — on VBAT, current-limited
| Step | Condition | Expect |
|---|---|---|
| 2.1 | 5.0 V on VBAT, limit 50 mA | buck **off** (below UVLO 5.64 V), < 1 mA |
| 2.2 | 7.4 V (2S), limit 200 mA | +5V = 5.00 ± 0.1 V, +3V3 = 3.30 ± 0.05 V, +3V3_IMU = 3.30 V, VCAP ≈ 1.2 V |
| 2.3 | sweep 7–25 V | 5 V stays within 2 %; input current falls as voltage rises |
| 2.4 | 25 V, 2 A load on +5V (AUX pin) for 10 min | regulator case < 85 °C, ripple < 30 mV p-p (scope at C5, short ground spring) |
| 2.5 | switch node (L1) | clean 1.4 MHz square wave, no ringing burst at the edges > 30 % of VIN |

## 3. MCU
1. SWD connect (TC2030): read IDCODE, flash a blink test on LED0 (PE4) and LED1 (PC13).
2. HSE: MCO output or SystemCoreClock check at 480 MHz; USB enumerates (needs an accurate 48 MHz).
3. BOOT0 button held at power-up → DFU device appears on USB.
4. USB-only power: board boots; VBAT ADC reads ≈ 4.3 V (expected, see Design notes §4.4).

## 4. Sensors and memory
| Test | Pass |
|---|---|
| ICM-42688-P WHO_AM_I over SPI1 at 1 MHz, then 24 MHz | 0x47 at both speeds |
| Gyro noise, board still, 8 kHz | < 0.1 °/s rms per axis; log 10 s |
| Gyro with motors spinning (no props), blackbox | identify frame/board resonance; compare with the noise floor |
| BMP280 chip-id over I2C2 (0x76) | 0x58; pressure plausible |
| W25Q128 JEDEC ID over SPI3 | EF 40 18; write/read 1 MB pattern |

## 5. Interfaces
- UART1 ↔ ELRS receiver: link + RSSI. UART2 ↔ GPS at 115200; I2C1 compass detected.
- UART3 ↔ HD VTX (MSP DisplayPort OSD). USART6 RX: SBUS from the air unit.
- DShot600 on M1–M8: scope each output; ESC beeps; motor direction with the ESC configurator.
- UART7 RX: ESC telemetry (RPM filter works).
- LED strip (PE5, TIM15) drives 10 WS2812; buzzer sounds on arm/disarm.
- ADC: VBAT at 8.4 / 16.8 / 25.2 V within 1 % after setting `vbat_scale`; current scale against a meter.

## 6. Flight readiness
Stack on soft mounts, props on, hover test; blackbox at 2 kHz logging; check gyro spectrum, motor
temperatures, 5 V droop at full throttle (< 100 mV).

### خلاصه‌ی فارسی
<div dir="rtl">

۱. پیش از برق: جهت قطعات و نبود اتصال کوتاه روی پایه‌های میکرو. ۲. اولین روشن کردن با منبع محدودشده‌ی جریان روی VBAT: زیر ۵٫۶ ولت باک باید خاموش بماند؛ در ۷٫۴ ولت ریل‌های ۵ و ۳٫۳ ولت درست باشند؛ تست بار ۲ آمپر و دما. ۳. اتصال SWD، تست کلاک و USB و حالت DFU. ۴. شناسایی ژیرو (WHO_AM_I برابر 0x47) در ۲۴ مگاهرتز، اندازه‌گیری نویز ژیرو، شناسایی فشارسنج و فلش. ۵. UARTها، خروجی‌های DShot با اسیلوسکوپ، تله‌متری ESC، نوار LED، بیزر و کالیبراسیون ADC. ۶. پرواز آزمایشی با لاگ blackbox و بررسی طیف نویز ژیرو.

</div>
