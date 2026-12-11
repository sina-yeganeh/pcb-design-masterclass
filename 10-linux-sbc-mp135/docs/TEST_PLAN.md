# 10 · Linux SBC — Bring-up & Test Plan

| # | Step | Pass criteria |
|---|---|---|
| 1 | Shorts: +5V, +3V3, +1V25, +1V35_CPU, +1V35, +3V3_USBHS to GND | all > 50 Ω (core rails can read low but not < 5 Ω) |
| 2 | 5 V lab supply, 300 mA limit, no SD card | +3V3 3.25–3.35, +1V25 1.24–1.28, +1V35_CPU 1.34–1.38, +1V35 1.32–1.37 V |
| 3 | Scope the sequence (VDD, VDDCORE, VDDCPU, DDR) | VDD first, VDDCORE ≈ 10 ms later, VDDCPU after VDDCORE; no rail above VDD + 0.3 V while VDD < 1 V |
| 4 | VREF_DDR, VDDA1V8_REG, VDD3V3_USBHS | 0.67 V ±1 %; 1.8 V; USBHS only after 1.8 V is up |
| 5 | Boot switch 0-0-0 (USB/UART), STM32CubeProgrammer over USB-C DFU | device enumerates, ROM code answers |
| 6 | Flash a DDR test (CubeMX DDR tool / U-Boot `mtest`) at 533 MHz | 0 errors; if errors, rerun at 400 MHz and record (see Design §6) |
| 7 | Write OpenSTLinux / Buildroot to microSD, boot switch 1-0-1 | kernel boots, console on UART4 at 115200 |
| 8 | Ethernet: `ethtool eth0`, iperf3 to a PC | 100 Mbit/s full duplex link, ≥ 90 Mbit/s TCP |
| 9 | USB-A host: USB stick + current-limit test (short VBUS_HOST) | stick mounts; TPS2051C flags fault, board keeps running |
| 10 | USB-C gadget (g_ether / ACM) | enumerates on the PC |
| 11 | Header: I2C scan, SPI loopback, UART loopback, PWM on PE9 | all pass |
| 12 | Thermal: `stress-ng` 30 min at 1 GHz | MPU case < 85 °C, VDDCPU stays ≥ 1.32 V under load steps |
