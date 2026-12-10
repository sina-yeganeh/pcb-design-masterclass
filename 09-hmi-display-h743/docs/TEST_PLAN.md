# 09 · HMI Controller — Bring-up & Test Plan

| # | Step | Pass criteria |
|---|---|---|
| 1 | Shorts: VIN, +5V3, +5V, VBUS, +3V3, +3V3A, VBAT to GND (unpowered) | all > 100 Ω |
| 2 | 24 V from a lab supply, 200 mA limit, no panel, MCU erased | +5V3 5.2–5.4 V, +5V 4.85–5.05 V, +3V3 3.25–3.35 V; input < 60 mA |
| 3 | Sweep VIN 7 → 36 V | starts at ≈ 7.6 V, regulates over 9–36 V; reverse polarity (−24 V): no current |
| 4 | USB-C only | +5V ≈ 4.65 V, +3V3 in spec; with 24 V also present, VBUS current ≈ 0 |
| 5 | SWD via Tag-Connect: read IDCODE, flash a blinky; SWO printf | LEDs blink, SWO text at 2 MHz |
| 6 | HSE / LSE: MCO1 = HSE on a scope; RTC with LSEDRV = medium-high | 25.000 MHz ±20 ppm; RTC runs, survives power-off on the CR1220 |
| 7 | SDRAM: FMC init (CL2, refresh 761), walking-ones + address-in-address test over 32 MB, 100 MHz | 0 errors over 10 passes; repeat at 85 °C ambient if possible |
| 8 | QSPI: read JEDEC ID (EF 40 18), erase/program/verify, memory-mapped read | ID correct, data verified |
| 9 | Panel attached: LTDC colour bars from SDRAM, PCLK 33 MHz | stable picture, no flicker or swapped colours |
| 10 | Backlight: CTRL PWM 0 → 100 % | LED current 0 → 20 mA (measure across R16: 0.2 V) |
| 11 | Touch: GT911 at 0x5D/0x14 responds; resistive: X/Y ADC readings track the stylus | coordinates within ±2 % after calibration |
| 12 | CAN-FD: loop with a USB-CAN adapter, 500 kbit/s nominal / 2 Mbit/s data, SW2-1 on | no error frames over 10⁶ frames |
| 13 | RS-485: Modbus RTU 115200 Bd with a USB-485 adapter, SW2-2 on; reset the MCU while the bus runs | no errors; bus not jammed during reset |
| 14 | USB FS device: CDC enumeration | enumerates on Windows/Linux |
| 15 | Full load: GUI animation (DMA2D) + CAN + RS-485 + backlight 100 %, 30 min | rails in spec, buck/LMR36510 < 70 °C, MCU < 85 °C |
| 16 | ESD (if equipment): ±8 kV contact on terminal pins and USB shell | no damage, recovers without reset (CAN/485) |
