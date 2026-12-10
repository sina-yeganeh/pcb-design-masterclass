# 08 · USB Oscilloscope — Bring-up & Test Plan

| # | Step | Pass criteria |
|---|---|---|
| 1 | Shorts: VBUS, +5V, +3V3, +1V1, +2V5, +3V0, ±4V0A to GND | all > 100 Ω |
| 2 | USB-C from a current-limited 5 V (500 mA limit), no firmware | +1V1 1.08–1.12 V, +3V3 3.25–3.35 V, +2V5, +3V0, ±4.0 V ±3 % ; input < 250 mA |
| 3 | PC enumerates FT2232H; program the 93LC56B with FT_Prog: port A "245 FIFO", port B "D2XX" | two interfaces visible |
| 4 | `openFPGALoader -c ft2232 --detect` over port B | ECP5 LFE5U-25F IDCODE 0x41111043 read |
| 5 | Load a test bitstream: LEDs blink, 1 kHz on PROBE_COMP, PLL 100 MHz on CH1/CH2_ENC (scope) | clean 100 MHz at the ADC ENC pins |
| 6 | Probe compensation: 10:1 probe on CH1 into the 1 kHz output, ÷10 range; adjust the probe trimmer, then C102 (C202) | flat square wave tops in both ranges |
| 7 | DC accuracy: 0 / ±0.4 V into ×1 G1; ±4 V into ÷10 G1; offset DAC sweep | codes within ±2 LSB after offset calibration |
| 8 | AC/DC relay and gain switch toggle | coupling and 5× gain step visible |
| 9 | Bandwidth: 1 MHz → 80 MHz sine at 0.5 V p-p into ×1 G1 | −3 dB point recorded (expect ≈ 50 MHz) |
| 10 | Noise: input shorted, 1000 captures | RMS noise in LSB recorded for each range |
| 11 | Streaming: FT245 FIFO throughput test | ≥ 7 MB/s sustained |
| 12 | Write the bitstream to the W25Q32, power-cycle | FPGA configures from flash (DONE high) |
| 13 | Over-voltage: ±12 V on ×1, ±50 V on ÷10 for 10 s | no damage, readings recover |

Bitstream tool chain: Yosys + nextpnr-ecp5 + ecppack (open source) or Lattice Diamond. The pin list is
in the schematic (U1 balls) and in Design notes §4.
