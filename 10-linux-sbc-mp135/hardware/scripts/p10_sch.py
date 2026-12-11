# Project 10 - Linux single-board computer: STM32MP135F + 512 MB DDR3L, discrete power, 100M Ethernet, USB, microSD.
# Schematic build (exec after pcbkit.py and the helper definitions of the P9 session)
P10 = REPO / "10-linux-sbc-mp135"
HW = P10 / "hardware"
NAME = "linux-sbc-mp135"
HW.mkdir(parents=True, exist_ok=True)
SCH = HW / f"{NAME}.kicad_sch"
PRO = HW / f"{NAME}.kicad_pro"
L = _L_orig

PWR = {"GND": "GND", "+5V": "+5V", "+3V3": "+3V3", "VBUS": "VBUS", "+3V3A": "VDDA",
       "+1V25": "+1V2", "+1V35": "+1V35", "+1V35_CPU": "+1V35"}
b = SchBuilder(paper="A1", power_nets=PWR)
C0603, C0805, C1206 = "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric"


def C(ref, at, value, n1, n2, fp=C0402, mpn="CL05B104KO5NNNC", rot=0, maker=SAM):
    b.add(ref, "Device", "C", at, rot=rot, value=value, fp=fp, nets={1: n1, 2: n2}, fields=cap(mpn, maker))


def Rr(ref, at, value, code, n1, n2, rot=0, fp=None, fields=None):
    b.add(ref, "Device", "R", at, rot=rot, value=value, fp=fp or R0402, nets={1: n1, 2: n2}, fields=fields or R4(code))


C10U = ("10u", C0603, "CL10A106KP8NNNC")
C22U = ("22u", C0805, "CL21A226MQQNNNE")
C1U = ("1u", C0402, "CL05A105KA5NQNC")
C47U = ("4.7u", C0603, "CL10A475KO8NNNC")
C22U4 = ("2.2u", C0402, "CL05A225MQ5NSNC")


def Cv(ref, at, spec, n1, n2, rot=0):
    C(ref, at, spec[0], n1, n2, fp=spec[1], mpn=spec[2], rot=rot)


cap_n = [100]


def caps(at, nets_values, step=7.62):
    x, y = at
    for i, (net, spec) in enumerate(nets_values):
        ref = f"C{cap_n[0]}"
        cap_n[0] += 1
        if spec == "100n":
            C(ref, (x + step * i, y), "100n", net, "GND")
        else:
            Cv(ref, (x + step * i, y), spec, net, "GND")


# ====================================================================== power: USB-C 5 V -> four bucks
PX, PY = 25, 45
b.note("Power: USB-C 5 V / 3 A -> 3.3 V (VDD), 1.25 V (VDDCORE), 1.35 V (VDDCPU, 1 GHz), 1.35 V (DDR3L) - discrete, ST AN5586 style",
       (PX - 5, PY - 18), size=2, bold=True)
b.add("J1", "Connector", "USB_C_Receptacle_USB2.0_16P", (PX, PY + 20), value="USB-C PWR/OTG",
      fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
      nets={"S1": "GND", "A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
            "A5": "CC1", "B5": "CC2", "A7": "OTG_DM", "B7": "OTG_DM", "A6": "OTG_DP", "B6": "OTG_DP", "A8": "NC", "B8": "NC"},
      fields={"Manufacturer": "Korean Hroparts", "MPN": "TYPE-C-31-M-12"})
Rr("R1", (PX + 22.86, PY + 40.64), "5.1k", "5K1", "CC1", "GND")
Rr("R2", (PX + 30.48, PY + 40.64), "5.1k", "5K1", "CC2", "GND")
b.add("U20", "Power_Protection", "USBLC6-2SC6", (PX + 50, PY + 20), value="USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6",
      nets={1: "OTG_DP", 6: "OTG_DP", 3: "OTG_DM", 4: "OTG_DM", 5: "VBUS", 2: "GND"},
      fields={"Manufacturer": "STMicroelectronics", "MPN": "USBLC6-2SC6"})
b.add("F1", "Device", "Polyfuse", (PX + 70, PY + 5), rot=90, value="2A hold", fp="Fuse:Fuse_1812_4532Metric",
      nets={1: "VBUS", 2: "+5V"}, fields={"Manufacturer": "Bourns", "MPN": "MF-MSMF200-2"})
Cv("C1", (PX + 82, PY + 15), C22U, "+5V", "GND")
Cv("C2", (PX + 89, PY + 15), C22U, "+5V", "GND")


def buck(ref, x, y, out, en, r_top, r_top_code, r_bot, r_bot_code, l_ref, refs):
    b.add(ref, "Regulator_Switching", "TLV62569DBV", (x, y), value="TLV62569DBV",
          nets={4: "+5V", 1: en, 2: "GND", 3: f"{ref}_SW", 5: f"{ref}_FB"},
          fields={"Manufacturer": "Texas Instruments", "MPN": "TLV62569DBVR"})
    Cv(refs[0], (x - 15, y + 15), C10U, "+5V", "GND")
    b.add(l_ref, "Device", "L", (x + 18, y), rot=90, value="2.2u", fp="Inductor_SMD:L_Taiyo-Yuden_NR-30xx",
          nets={1: f"{ref}_SW", 2: out}, fields={"Manufacturer": "Taiyo Yuden", "MPN": "NR3015T2R2M"})
    Rr(refs[1], (x + 30, y + 8), r_top, r_top_code, out, f"{ref}_FB")
    Rr(refs[2], (x + 30, y + 20), r_bot, r_bot_code, f"{ref}_FB", "GND")
    Cv(refs[3], (x + 40, y + 15), C22U, out, "GND")
    Cv(refs[4], (x + 47, y + 15), C22U, out, "GND")
    C(refs[5], (x + 36, y + 2), "22p", out, f"{ref}_FB", mpn="CL05C220JB5NNNC")


BX = PX + 105
buck("U2", BX, PY + 5, "+3V3", "+5V", "453k", "453K", "100k", "100K", "L2", ("C3", "R3", "R4", "C4", "C5", "C6"))
buck("U3", BX + 75, PY + 5, "+1V25", "EN_CORE", "110k", "110K", "100k", "100K", "L3", ("C7", "R5", "R6", "C8", "C9", "C10"))
buck("U4", BX + 150, PY + 5, "+1V35_CPU", "EN_CPU", "127k", "127K", "100k", "100K", "L4", ("C11", "R7", "R8", "C12", "C13", "C14"))
buck("U5", BX + 225, PY + 5, "+1V35", "EN_DDR", "124k", "124K", "100k", "100K", "L5", ("C15", "R9", "R10", "C16", "C17", "C18"))
# sequencing: VDD (3.3 V) first, then VDDCORE, then VDDCPU (RC delays from +3V3); DDR after VDD
SQX, SQY = BX + 60, PY + 45
b.note("Sequencing: EN pins ramp from +3V3 through RC delays: VDD -> VDDCORE (~10 ms) -> VDDCPU (~22 ms); DDR after VDD",
       (SQX - 40, SQY - 8), size=1.5, bold=True)
Rr("R11", (SQX, SQY), "100k", "100K", "+3V3", "EN_CORE")
C("C19", (SQX + 8, SQY + 10), "100n", "EN_CORE", "GND")
Rr("R12", (SQX + 20, SQY), "220k", "220K", "+3V3", "EN_CPU")
C("C20", (SQX + 28, SQY + 10), "100n", "EN_CPU", "GND")
Rr("R13", (SQX + 40, SQY), "100k", "100K", "+3V3", "EN_DDR")
C("C21", (SQX + 48, SQY + 10), "100n", "EN_DDR", "GND")
# DDR reference: VDDQ/2 from a 1k/1k divider, decoupled at every VREF pin
Rr("R14", (SQX + 80, SQY), "1k 1%", "1K", "+1V35", "VREF_DDR")
Rr("R15", (SQX + 80, SQY + 15), "1k 1%", "1K", "VREF_DDR", "GND")
C("C22", (SQX + 90, SQY + 15), "100n", "VREF_DDR", "GND")
# VDD3V3_USBHS only after the internal 1.8 V regulator is up (load switch on VDDA1V8_REG)
b.add("U6", "Power_Management", "TPS22917DBV", (SQX + 130, SQY + 5), value="TPS22917DBV",
      nets={1: "+3V3", 3: "VDDA1V8_REG", 2: "GND", 6: "+3V3_USBHS", 4: "NC", 5: "NC"},
      fields={"Manufacturer": "Texas Instruments", "MPN": "TPS22917DBVR"})
C("C23", (SQX + 115, SQY + 15), "100n", "+3V3", "GND")
Cv("C24", (SQX + 148, SQY + 15), C1U, "+3V3_USBHS", "GND")
b.add("FB1", "Device", "FerriteBead_Small", (SQX + 175, SQY), rot=90, value="600R@100MHz", fp="Inductor_SMD:L_0603_1608Metric",
      nets={1: "+3V3", 2: "+3V3A"}, fields={"Manufacturer": "Murata", "MPN": "BLM18KG601SN1D"})
Cv("C25", (SQX + 185, SQY + 10), C1U, "+3V3A", "GND")
C("C26", (SQX + 192, SQY + 10), "100n", "+3V3A", "GND")

# ====================================================================== MPU
MX, MY = 200, 300
b.note("STM32MP135FAE7 - Cortex-A7 1 GHz, LFBGA-289 0.8 mm: DDR3L, SDMMC1 (boot), ETH1 RMII, USB HS host + OTG, UART4 console",
       (MX - 80, MY - 150), size=2, bold=True)
MPU_SIG = {
    "PC8": "SD_D0", "PC9": "SD_D1", "PC10": "SD_D2", "PC11": "SD_D3", "PC12": "SD_CK_MPU", "PD2": "SD_CMD",
    "PA1": "ETH_REF_CLK", "PA7": "ETH_CRS_DV", "PC4": "ETH_RXD0", "PC5": "ETH_RXD1", "PB11": "ETH_TX_EN",
    "PG13": "ETH_TXD0", "PG14": "ETH_TXD1", "PA2": "ETH_MDIO", "PG2": "ETH_MDC", "PA0": "PHY_RST",
    "PD6": "CONSOLE_TX", "PD8": "CONSOLE_RX",
    "PF14": "SWCLK", "PF15": "SWDIO", "PH5": "SWO",
    "PI4": "BOOT0", "PI5": "BOOT1", "PI6": "BOOT2",
    "PH0": "HSE_IN", "PH1": "HSE_OUT", "PC14": "LSE_IN", "PC15": "LSE_OUT",
    "PE5": "USBH_EN", "PA3": "USBH_FLT", "PA6": "LED_USER", "PA5": "BTN_USER",
    "PD12": "HDR_SCL", "PE8": "HDR_SDA", "PE12": "HDR_SCK", "PE13": "HDR_MISO", "PE11": "HDR_MOSI", "PE14": "HDR_CS",
    "PB6": "HDR_TX", "PD14": "HDR_RX", "PE9": "HDR_PWM", "PE7": "HDR_GPIO1", "PE10": "HDR_GPIO2", "PG4": "HDR_GPIO3",
    "USB_DP1": "USBH_DP", "USB_DM1": "USBH_DM", "USB_DP2": "OTG_DP", "USB_DM2": "OTG_DM", "USB_RREF": "USB_RREF",
    "NRST": "NRST", "PDR_ON": "+3V3", "BYPASS_REG1V8": "GND", "VDDA1V8_REG": "VDDA1V8_REG", "VDDA1V1_REG": "VDDA1V1_REG",
    "VDD": "+3V3", "VDD_ANA": "+3V3", "VDD_PLL": "+3V3", "VDD_PLL2": "+3V3", "VDDSD1": "+3V3", "VDDSD2": "+3V3", "VBAT": "+3V3",
    "VDDA": "+3V3A", "VREF+": "+3V3A", "VREF-": "GND", "VDD3V3_USBHS": "+3V3_USBHS",
    "VDDCORE": "+1V25", "VDDCPU": "+1V35_CPU", "VDDQ_DDR": "+1V35",
    "VSS": "GND", "VSSA": "GND", "VSS_ANA": "GND", "VSS_PLL": "GND", "VSS_PLL2": "GND", "VSS_USBHS": "GND",
    "DDR_VREF": "VREF_DDR", "DDR_ZQ": "DDR_ZQ_MPU",
}
for i in range(16):
    MPU_SIG[f"DDR_DQ{i}"] = f"DDR_DQ{i}"
for i in range(15):
    MPU_SIG[f"DDR_A{i}"] = f"DDR_A{i}"
for k in ("BA0", "BA1", "BA2", "CKE", "CSN", "RASN", "CASN", "WEN", "ODT", "RESETN", "DQM0", "DQM1", "DQS0P", "DQS0N", "DQS1P", "DQS1N",
          "CLKP", "CLKN"):
    MPU_SIG[f"DDR_{k}"] = f"DDR_{k}"
mpu_nets = {num: MPU_SIG.get(nm, "NC") for num, nm, typ in mp["units"][1]}
b.add("U1", "MCU_ST_STM32MP1", "STM32MP135FAEx", (MX, MY), value="STM32MP135FAE7", fp="Package_BGA:LFBGA-289_14x14mm_Layout17x17_P0.8mm",
      nets=mpu_nets, fields={"Manufacturer": "STMicroelectronics", "MPN": "STM32MP135FAE7"})
DX, DY = 25, 175
b.note("MPU decoupling (one 100 nF per ball group, bulk per rail) + internal-regulator capacitors", (DX - 5, DY - 10), size=1.5, bold=True)
caps((DX, DY), [("+3V3", "100n")] * 8 + [("+3V3", C47U)])
caps((DX, DY + 25), [("+1V25", "100n")] * 6 + [("+1V25", C10U)])
caps((DX, DY + 50), [("+1V35_CPU", "100n")] * 4 + [("+1V35_CPU", C10U)])
caps((DX, DY + 75), [("+1V35", "100n")] * 6 + [("+1V35", C10U)])
caps((DX, DY + 100), [("VDDA1V8_REG", C22U4), ("VDDA1V1_REG", C1U), ("+3V3A", "100n"), ("+3V3_USBHS", "100n"), ("VREF_DDR", "100n")])
MX2, MY2 = 100, 480
Rr("R16", (MX2 + 50, MY2), "3k 1%", "3K", "USB_RREF", "GND")
Rr("R17", (MX2 + 60, MY2), "240 1%", "240R", "DDR_ZQ_MPU", "GND")
C("C90", (MX2 + 70, MY2), "100n", "NRST", "GND")
b.add("SW1", "Switch", "SW_Push", (MX2 + 85, MY2 - 5), rot=90, value="RESET", fp="Button_Switch_SMD:SW_SPST_B3U-1000P",
      nets={1: "NRST", 2: "GND"}, fields={"Manufacturer": "Omron", "MPN": "B3U-1000P"})
b.add("Y1", "Device", "Crystal_GND24", (MX2 + 20, MY2 + 30), value="24MHz CL10pF", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
      nets={1: "HSE_IN", 3: "HSE_OUT", 2: "GND", 4: "GND"}, fields={"Manufacturer": "Abracon", "MPN": "ABM8-24.000MHZ-10-1-U-T"})
C("C91", (MX2 + 10, MY2 + 42), "12p", "HSE_IN", "GND", mpn="CL05C120JB5NNNC")
C("C92", (MX2 + 30, MY2 + 42), "12p", "HSE_OUT", "GND", mpn="CL05C120JB5NNNC")
b.add("Y2", "Device", "Crystal", (MX2 + 60, MY2 + 30), value="32.768kHz CL7pF", fp="Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm",
      nets={1: "LSE_IN", 2: "LSE_OUT"}, fields={"Manufacturer": "Abracon", "MPN": "ABS06-32.768KHZ-7-T"})
C("C93", (MX2 + 50, MY2 + 42), "10p", "LSE_IN", "GND", mpn="CL05C100JB5NNNC")
C("C94", (MX2 + 70, MY2 + 42), "10p", "LSE_OUT", "GND", mpn="CL05C100JB5NNNC")
b.add("SW2", "Switch", "SW_DIP_x03", (MX2 + 110, MY2 + 20), value="BOOT (SD = 1-0-1)",
      fp="Button_Switch_SMD:SW_DIP_SPSTx03_Slide_6.7x9.18mm_W6.73mm_P2.54mm_LowProfile_JPin",
      nets={1: "+3V3", 2: "+3V3", 3: "+3V3", 6: "BOOT0", 5: "BOOT1", 4: "BOOT2"}, fields={"Manufacturer": "CUI", "MPN": "DS04-254-1L-03BK-SMT"})
Rr("R18", (MX2 + 125, MY2 + 40), "10k", "10K", "BOOT0", "GND")
Rr("R19", (MX2 + 132, MY2 + 40), "10k", "10K", "BOOT1", "GND")
Rr("R20", (MX2 + 139, MY2 + 40), "10k", "10K", "BOOT2", "GND")

# ====================================================================== DDR3L
RX_, RY_ = 380, 240
b.note("DDR3L 4 Gbit (256M x 16) MT41K256M16TW-107 - point-to-point, no VTT (single device, < 30 mm)", (RX_ - 40, RY_ - 60), size=2, bold=True)
DQ_REMAP = {'DQ11': 0, 'DQ13': 4, 'DQ9': 1, 'DQ15': 3, 'DQ8': 5, 'DQ12': 2, 'DQ10': 6, 'DQ14': 7, 'DQ2': 8, 'DQ6': 10, 'DQ0': 9, 'DQ4': 11, 'DQ1': 13, 'DQ7': 12, 'DQ3': 14, 'DQ5': 15}
ddr = {}
ddr_sym = {num: nm for num, nm, typ in dd["units"][0] + dd["units"][1]}
for num, nm in ddr_sym.items():
    n_ = nm.replace("~{", "").replace("}", "")
    if nm.startswith("DQ"):
        # byte lanes swapped for the layout: MPU lane 0 (DQ0-7, DQS0, DQM0) -> device upper lane (DQ8-15, UDQS, UDM)
        # bits permuted inside each byte lane so that the bus routes as four order-preserving layer groups
        # (DRAM rotated 270 deg); device DQ8-15 + UDQS/UDM = MPU lane 0, device DQ0-7 + LDQS/LDM = MPU lane 1
        ddr[num] = f"DDR_DQ{DQ_REMAP[nm]}"
    elif nm.startswith("A"):
        ddr[num] = "DDR_A" + n_.split("/")[0][1:]
    elif nm in ("BA0", "BA1", "BA2", "CKE", "ODT"):
        ddr[num] = f"DDR_{nm}"
    elif nm == "CK":
        ddr[num] = "DDR_CLKP"
    elif nm == "~{CK}":
        ddr[num] = "DDR_CLKN"
    elif nm == "~{CS}":
        ddr[num] = "DDR_CSN"
    elif nm == "~{RAS}":
        ddr[num] = "DDR_RASN"
    elif nm == "~{CAS}":
        ddr[num] = "DDR_CASN"
    elif nm == "~{WE}":
        ddr[num] = "DDR_WEN"
    elif nm == "~{RESET}":
        ddr[num] = "DDR_RESETN"
    elif nm == "LDQS":
        ddr[num] = "DDR_DQS1P"
    elif nm == "~{LDQS}":
        ddr[num] = "DDR_DQS1N"
    elif nm == "UDQS":
        ddr[num] = "DDR_DQS0P"
    elif nm == "~{UDQS}":
        ddr[num] = "DDR_DQS0N"
    elif nm == "LDM":
        ddr[num] = "DDR_DQM1"
    elif nm == "UDM":
        ddr[num] = "DDR_DQM0"
    elif nm == "ZQ":
        ddr[num] = "DDR_ZQ_MEM"
    elif nm in ("V_{REFCA}", "V_{REFDQ}"):
        ddr[num] = "VREF_DDR"
    elif nm in ("V_{DD}", "V_{DDQ}"):
        ddr[num] = "+1V35"
    elif nm in ("V_{SS}", "V_{SSQ}"):
        ddr[num] = "GND"
    else:
        ddr[num] = "NC"
b.add("U7", "Memory_RAM", "MT41K256M16TW", (RX_, RY_), value="MT41K256M16TW-107", fp="Package_BGA:Micron_FBGA-96_8x14mm_Layout9x16_P0.8mm",
      nets=ddr, fields={"Manufacturer": "Micron", "MPN": "MT41K256M16TW-107:P"})
Rr("R21", (RX_ + 40, RY_ + 70), "240 1%", "240R", "DDR_ZQ_MEM", "GND")
caps((RX_ - 20, RY_ + 85), [("+1V35", "100n")] * 8 + [("+1V35", C10U), ("+1V35", C10U), ("VREF_DDR", "100n"), ("VREF_DDR", "100n")])

# ====================================================================== microSD (boot)
SX, SY = 540, 90
b.note("microSD (boot media, SDMMC1 4-bit, 3.3 V) - 47k pull-ups, 33R on CLK", (SX - 30, SY - 25), size=2, bold=True)
b.add("J2", "Connector", "Micro_SD_Card", (SX, SY), value="microSD", fp="Connector_Card:microSD_HC_Molex_104031-0811",
      nets={1: "SD_D2", 2: "SD_D3", 3: "SD_CMD", 4: "+3V3", 5: "SD_CK", 6: "GND", 7: "SD_D0", 8: "SD_D1", 9: "GND"},
      fields={"Manufacturer": "Molex", "MPN": "1040310811"})
Rr("R22", (SX - 40, SY + 30), "33", "33R", "SD_CK_MPU", "SD_CK", rot=90)
for i, n_ in enumerate(["SD_D0", "SD_D1", "SD_D2", "SD_D3", "SD_CMD"]):
    Rr(f"R{23 + i}", (SX - 40 + 7.62 * i, SY - 15), "47k", "47K", "+3V3", n_)
caps((SX + 25, SY + 30), [("+3V3", "100n"), ("+3V3", C10U)])

# ====================================================================== Ethernet
EX, EY = 540, 210
b.note("10/100 Ethernet: LAN8742A RMII PHY (REF_CLK-out mode: 25 MHz crystal, 50 MHz to the MPU) + RJ45 with magnetics",
       (EX - 60, EY - 45), size=2, bold=True)
b.add("U8", "Interface_Ethernet", "LAN8742A", (EX, EY), value="LAN8742A-CZ", fp="Package_DFN_QFN:VQFN-24-1EP_4x4mm_P0.5mm_EP2.5x2.5mm_ThermalVias",
      nets={17: "ETH_TXD0", 18: "ETH_TXD1", 16: "ETH_TX_EN", 8: "ETH_RXD0", 7: "ETH_RXD1", 10: "PHY_RXER", 11: "ETH_CRS_DV",
            12: "ETH_MDIO", 13: "ETH_MDC", 15: "PHY_RST", 14: "PHY_REFCLKO", 5: "PHY_XI", 4: "PHY_XO", 9: "+3V3", 6: "PHY_VDDCR",
            19: "+3V3", 25: "GND", 1: "+3V3", 21: "ETH_TXP", 20: "ETH_TXN", 23: "ETH_RXP", 22: "ETH_RXN", 24: "PHY_RBIAS",
            3: "PHY_REGOFF", 2: "PHY_NINTSEL"},
      fields={"Manufacturer": "Microchip", "MPN": "LAN8742A-CZ-TR"})
Rr("R30", (EX - 40, EY + 30), "22", "22R", "PHY_REFCLKO", "ETH_REF_CLK", rot=90)
Rr("R31", (EX - 50, EY - 25), "1.5k", "1K5", "+3V3", "ETH_MDIO")
Rr("R32", (EX - 57, EY - 25), "10k", "10K", "+3V3", "PHY_RST")
Rr("R33", (EX + 20, EY + 40), "12.1k 1%", "12K1", "PHY_RBIAS", "GND")
Rr("R34", (EX + 30, EY + 40), "10k", "10K", "PHY_NINTSEL", "GND")
Rr("R35", (EX + 40, EY + 40), "10k", "10K", "PHY_REGOFF", "GND")
Rr("R36", (EX + 50, EY + 40), "10k", "10K", "PHY_RXER", "GND")
b.add("Y3", "Device", "Crystal_GND24", (EX - 20, EY + 55), value="25MHz CL10pF", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
      nets={1: "PHY_XI", 3: "PHY_XO", 2: "GND", 4: "GND"}, fields={"Manufacturer": "Abracon", "MPN": "ABM8-25.000MHZ-10-B1U-T"})
C("C95", (EX - 30, EY + 67), "12p", "PHY_XI", "GND", mpn="CL05C120JB5NNNC")
C("C96", (EX - 10, EY + 67), "12p", "PHY_XO", "GND", mpn="CL05C120JB5NNNC")
caps((EX + 60, EY + 55), [("PHY_VDDCR", C1U), ("PHY_VDDCR", "100n"), ("+3V3", "100n"), ("+3V3", "100n"), ("+3V3", C10U)])
for i, n_ in enumerate(["ETH_TXP", "ETH_TXN", "ETH_RXP", "ETH_RXN"]):
    Rr(f"R{37 + i}", (EX + 60 + 7.62 * i, EY - 25), "49.9 1%", "49R9", "ETH_TERM", n_)
b.add("FB2", "Device", "FerriteBead_Small", (EX + 100, EY - 35), rot=90, value="600R@100MHz", fp="Inductor_SMD:L_0603_1608Metric",
      nets={1: "+3V3", 2: "ETH_TERM"}, fields={"Manufacturer": "Murata", "MPN": "BLM18KG601SN1D"})
C("C97", (EX + 110, EY - 25), "100n", "ETH_TERM", "GND")
b.add("J3", "Connector", "RJ45_Hanrun_HR911105A_Horizontal", (EX + 140, EY), value="RJ45 HR911105A",
      fp="Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal",
      nets={1: "ETH_TXP", 2: "ETH_TXN", 3: "ETH_RXP", 6: "ETH_RXN", 4: "ETH_TERM", 5: "ETH_TERM", 8: "GND", "SH": "GND", 7: "NC",
            9: "NC", 10: "NC", 11: "NC", 12: "NC"},
      fields={"Manufacturer": "HanRun", "MPN": "HR911105A"})

# ====================================================================== USB host
HX, HY = 540, 330
b.note("USB 2.0 HS host port: TPS2051C 0.5 A power switch with fault flag + ESD", (HX - 30, HY - 20), size=2, bold=True)
b.add("U9", "Power_Management", "TPS2051CDBV", (HX, HY), value="TPS2051CDBV",
      nets={5: "+5V", 4: "USBH_EN", 2: "GND", 1: "VBUS_HOST", 3: "USBH_FLT"}, fields={"Manufacturer": "Texas Instruments", "MPN": "TPS2051CDBVR"})
Rr("R41", (HX - 20, HY - 10), "47k", "47K", "+3V3", "USBH_FLT")
Rr("R42", (HX - 27, HY + 10), "100k", "100K", "USBH_EN", "GND")
C("C98", (HX - 15, HY + 15), "1u", "+5V", "GND", mpn="CL05A105KA5NQNC")
Cv("C99", (HX + 20, HY + 15), C22U, "VBUS_HOST", "GND")
b.add("J4", "Connector", "USB_A", (HX + 60, HY), value="USB-A host", fp="Connector_USB:USB_A_Molex_67643_Horizontal",
      nets={1: "VBUS_HOST", 2: "USBH_DM", 3: "USBH_DP", 4: "GND", 5: "GND"}, fields={"Manufacturer": "Molex", "MPN": "67643-0910"})
b.add("U10", "Power_Protection", "USBLC6-2SC6", (HX + 35, HY + 30), value="USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6",
      nets={1: "USBH_DP", 6: "USBH_DP", 3: "USBH_DM", 4: "USBH_DM", 5: "VBUS_HOST", 2: "GND"},
      fields={"Manufacturer": "STMicroelectronics", "MPN": "USBLC6-2SC6"})

# ====================================================================== console, debug, header, LED, button
GX, GY = 360, 430
b.note("Console (UART4), SWD (Tag-Connect), 20-pin expansion header, user LED + button", (GX - 30, GY - 20), size=2, bold=True)
SH4 = "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"
b.add("J5", "Connector_Generic_MountingPin", "Conn_01x04_MountingPin", (GX - 20, GY), value="CONSOLE", fp=SH4,
      nets={1: "+3V3", 2: "CONSOLE_TX", 3: "CONSOLE_RX", 4: "GND", "MP": "GND"}, fields={"Manufacturer": "JST", "MPN": "SM04B-SRSS-TB(LF)(SN)"})
b.add("J6", "Connector", "Conn_ARM_SWD_TagConnect_TC2030-NL", (GX + 10, GY), value="TC2030-NL SWD",
      fp="Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical",
      nets={1: "+3V3", 2: "SWDIO", 3: "NRST", 4: "SWCLK", 5: "GND", 6: "SWO"})
hdr = {1: "+3V3", 2: "+5V", 3: "HDR_SDA", 4: "+5V", 5: "HDR_SCL", 6: "GND", 7: "HDR_PWM", 8: "HDR_TX", 9: "GND", 10: "HDR_RX",
       11: "HDR_GPIO1", 12: "HDR_GPIO2", 13: "HDR_GPIO3", 14: "GND", 15: "HDR_CS", 16: "HDR_MOSI", 17: "+3V3", 18: "HDR_MISO",
       19: "HDR_SCK", 20: "GND"}
b.add("J7", "Connector_Generic", "Conn_02x10_Odd_Even", (GX + 50, GY + 5), value="EXPANSION",
      fp="Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical", nets=hdr, fields={"Manufacturer": "Amphenol", "MPN": "G800W306018LF"})
Rr("R43", (GX + 85, GY - 10), "2.2k", "2K2", "+3V3", "HDR_SCL")
Rr("R44", (GX + 92, GY - 10), "2.2k", "2K2", "+3V3", "HDR_SDA")
for i, (rl, dl, net, colour, mpn, rv, code) in enumerate([("R45", "D1", "LED_USER", "GREEN", "19-217/GHC-YR1S2/3T", "1k", "1K"),
                                                          ("R46", "D2", "+3V3", "RED", "19-217/R6C-AL1M2VY/3T", "2.2k", "2K2")]):
    x = GX + 110 + 12.7 * i
    Rr(rl, (x, GY), rv, code, net, f"LED_{colour}_A")
    b.add(dl, "Device", "LED", (x, GY + 15), rot=90, value=colour.lower(), fp="LED_SMD:LED_0603_1608Metric",
          nets={2: f"LED_{colour}_A", 1: "GND"}, fields={"Manufacturer": "Everlight", "MPN": mpn})
b.add("SW3", "Switch", "SW_Push", (GX + 150, GY + 5), rot=90, value="USER", fp="Button_Switch_SMD:SW_SPST_B3U-1000P",
      nets={1: "BTN_USER", 2: "GND"}, fields={"Manufacturer": "Omron", "MPN": "B3U-1000P"})
Rr("R47", (GX + 158, GY - 8), "10k", "10K", "+3V3", "BTN_USER")
for i in range(4):
    b.add(f"H{i + 1}", "Mechanical", "MountingHole", (GX + 180 + 12.7 * i, GY + 5), value="M2.5", fp="MountingHole:MountingHole_2.7mm_M2.5")
b.add_flags(["VBUS", "GND", "+5V", "+3V3", "+1V25", "+1V35", "+1V35_CPU", "+3V3A", "VDDA1V8_REG", "VDDA1V1_REG",
             "PHY_VDDCR"], (GX - 20, GY + 40))

LINKS = [("J1", "A7", "J1", "B7"), ("J1", "A6", "J1", "B6"), ("R3", 2, "R4", 1), ("R5", 2, "R6", 1), ("R7", 2, "R8", 1), ("R9", 2, "R10", 1),
         ("U2", 3, "L2", 1), ("U3", 3, "L3", 1), ("U4", 3, "L4", 1), ("U5", 3, "L5", 1),
         ("R11", 2, "C19", 1), ("R12", 2, "C20", 1), ("R13", 2, "C21", 1), ("R14", 2, "R15", 1), ("C22", 1, "R15", 1),
         ("C91", 1, "Y1", 1), ("C92", 1, "Y1", 3), ("C93", 1, "Y2", 1), ("C94", 1, "Y2", 2), ("SW1", 1, "C90", 1),
         ("C95", 1, "Y3", 1), ("C96", 1, "Y3", 3), ("FB2", 2, "C97", 1),
         ("D1", 2, "R45", 2), ("D2", 2, "R46", 2), ("SW3", 1, "R47", 2), ("U9", 4, "R42", 1), ("C6", 2, "R3", 2), ("C10", 2, "R5", 2), ("C14", 2, "R7", 2), ("C18", 2, "R9", 2),
         ("C24", 1, "U6", 6)]
LINK_FAIL = []
for a, pa, c, pc in LINKS:
    try:
        b.link((a, pa), (c, pc))
    except Exception as exc:
        LINK_FAIL.append((a, pa, c, pc, str(exc)[:140]))
