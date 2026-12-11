# Sourcing - JLCPCB / LCSC part numbers

Every schematic symbol now carries an `LCSC` field (and an `MPN` where the part was replaced), so each
`fabrication/bom-jlcpcb.csv` can be uploaded to JLCPCB assembly as is.

How the numbers were chosen (2026-12-11): each MPN was looked up in the JLCPCB parts catalogue and only an
**exact model match** was accepted, preferring *Basic* parts and parts in stock. Where the exact part was out of
stock, an equivalent with the same value, package and rating replaced it and the `MPN` field was updated too
(e.g. crystals: same frequency, load capacitance and package; NDK NX2016SA for the STM32WL 32 MHz as in ST's
reference designs; LMR51430**XDDCR** = the 500 kHz version the P4 inductor was sized for).

| Project | BOM lines with LCSC | Placed parts covered |
|---|---|---|
| 01 | 31 / 31 | 46 / 46 |
| 02 | 43 / 44 | 73 / 75 |
| 03 | 21 / 24 | 32 / 35 |
| 04 | 41 / 45 | 82 / 86 |
| 05 | 49 / 53 | 79 / 84 |
| 06 | 40 / 48 | 67 / 81 |
| 07 | 26 / 43 | 141 / 174 |
| 08 | 51 / 56 | 176 / 201 |
| 09 | 57 / 67 | 101 / 120 |
| 10 | 47 / 53 | 151 / 166 |

Lines without a number are mostly not real purchased parts: solder pads (P7 motor/battery pads),
Tag-Connect footprints, generic pin headers and DNP positions.

## Parts JLCPCB cannot place today (check again before ordering - stock changes daily)

| Project | Ref | Part | LCSC | Action |
|---|---|---|---|---|
| 02 | J2, J3 | CUI SJ1-3523N 3.5 mm jack | C20182914 | out of stock at JLCPCB - hand-solder or consign |
| 02 | U5, U6 | TI BUF634AIDDAR | C2864582 | out of stock - order from TI/Mouser and consign |
| 02 | C20, C21 | 1 uF film 5 mm (MKS2) | - | not stocked - through-hole, hand-solder |
| 05 | J2 | JST S2B-PH-SM4-TB | C295747 | low stock (2 pcs) - check before ordering |
| 06 | U7 | Bosch BMP280 | C83291 | out of stock - consign (or BMP388/DPS310 with a footprint check) |
| 07 | U101-U401 | STM32G071KBU6 | C529350 | out of stock - consign; the ESC firmware (AM32) needs exactly this family |
| 08 | C102, C202 | Murata TZC3Z030A110R00 trimmer | C334001 | out of stock - hand-fit after assembly (it is a calibration part anyway) |
| 08 | U103, U203 | TI TS5A3159DBVR | C92485 | out of stock - consign |
| 08 | U104, U204 | ADI AD9283BRSZ-100 | C653446 | out of stock - consign |
| 08/09/10 | L (2.2 uH), L3 P9 (10 uH) | Taiyo Yuden NR3015T2R2M / NR3015T100M | C86423 / C87168 | out of stock - an NR3015-footprint equivalent must be checked for Isat before substituting |
| 09 | U3 | STM32H743ZIT6 | C114408 | out of stock - consign |
| 09 | BT1 | Keystone 3001 CR1220 holder | - | not stocked - hand-solder |
| 09 | D10 | yellow 0603 LED | - | no LCSC match found - any 0603 yellow LED |
| 10 | SW2 | CUI DS04-254-1L-03BK-SMT | - | not stocked - consign |

---

## خلاصه (فارسی)

همه‌ی نمادهای شماتیک حالا فیلد `LCSC` دارند و فایل `bom-jlcpcb.csv` هر پروژه مستقیماً برای مونتاژ JLCPCB قابل آپلود است.
هر MPN در کاتالوگ JLCPCB جست‌وجو شد و فقط **تطابق دقیق مدل** پذیرفته شد (اولویت با قطعات Basic و موجود). اگر قطعه‌ی
دقیق موجود نبود، معادلی با همان مقدار، پکیج و رِیتینگ جایگزین شد و فیلد MPN هم عوض شد. جدول بالا قطعاتی را نشان می‌دهد
که امروز موجود نیستند و باید جداگانه تهیه (consign) یا دستی لحیم شوند. موجودی روزانه عوض می‌شود؛ قبل از سفارش دوباره چک کنید.
