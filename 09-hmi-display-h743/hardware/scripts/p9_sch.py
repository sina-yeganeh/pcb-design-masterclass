# Project 09 - Industrial HMI controller: STM32H743ZI + 32 MB SDRAM + RGB565 LCD + touch + CAN-FD + RS-485.
# Schematic build (exec after pcbkit.py)
P9 = REPO / "09-hmi-display-h743"
HW = P9 / "hardware"
NAME = "hmi-display-h743"
HW.mkdir(parents=True, exist_ok=True)
SCH = HW / f"{NAME}.kicad_sch"
PRO = HW / f"{NAME}.kicad_pro"
L = _L_orig

PWR = {"GND": "GND", "+5V": "+5V", "+3V3": "+3V3", "VBUS": "VBUS", "+3V3A": "VDDA", "VIN": "VCC", "+5V3": "+5V", "VBAT": "+BATT"}
b = SchBuilder(paper="A2", power_nets=PWR)
C0603, R0603, C0805, C1206 = ("Capacitor_SMD:C_0603_1608Metric", "Resistor_SMD:R_0603_1608Metric",
                              "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric")


def C(ref, at, value, n1, n2, fp=C0402, mpn="CL05B104KO5NNNC", rot=0, maker=SAM):
    b.add(ref, "Device", "C", at, rot=rot, value=value, fp=fp, nets={1: n1, 2: n2}, fields=cap(mpn, maker))


def Rr(ref, at, value, code, n1, n2, rot=0, fp=None, fields=None):
    b.add(ref, "Device", "R", at, rot=rot, value=value, fp=fp or R0402, nets={1: n1, 2: n2}, fields=fields or R4(code))


C10U = ("10u", C0603, "CL10A106KP8NNNC")
C22U = ("22u", C0805, "CL21A226MQQNNNE")
C1U = ("1u", C0402, "CL05A105KA5NQNC")
C47U = ("4.7u", C0603, "CL10A475KO8NNNC")


def Cv(ref, at, spec, n1, n2, rot=0):
    C(ref, at, spec[0], n1, n2, fp=spec[1], mpn=spec[2], rot=rot)


# ====================================================================== power: 9-36 V input -> 5.3 V -> OR -> 5 V -> 3.3 V
PX, PY = 25, 45
b.note("Power input: 9-36 V (24 V nominal) -> reverse diode -> fuse -> TVS -> 5.3 V / 1 A buck (LMR36510, 65 V rated)",
       (PX - 5, PY - 18), size=2, bold=True)
b.add("D1", "Diode", "SS36", (PX + 10, PY), rot=180, value="SS36", fp="Diode_SMD:D_SMA",
      nets={2: "VIN_RAW", 1: "VIN_PROT"}, fields={"Manufacturer": "onsemi", "MPN": "SS36"})
b.add("F1", "Device", "Fuse", (PX + 28, PY), rot=90, value="1A 63V", fp="Fuse:Fuse_1206_3216Metric",
      nets={1: "VIN_PROT", 2: "VIN"}, fields={"Manufacturer": "Littelfuse", "MPN": "0466001.NR"})
b.add("D2", "Diode", "SMAJ33A", (PX + 42, PY + 12), rot=90, value="SMAJ33A", fp="Diode_SMD:D_SMA",
      nets={1: "VIN", 2: "GND"}, fields={"Manufacturer": "Littelfuse", "MPN": "SMAJ33A"})
C("C1", (PX + 52, PY + 12), "4.7u 50V", "VIN", "GND", fp=C1206, mpn="CL31B475KBHNNNE")
C("C2", (PX + 60, PY + 12), "4.7u 50V", "VIN", "GND", fp=C1206, mpn="CL31B475KBHNNNE")
C("C3", (PX + 68, PY + 12), "100n 100V", "VIN", "GND", fp=C0603, mpn="CL10B104KC8NNNC")
Rr("R1", (PX + 78, PY + 5), "100k", "100K", "VIN", "BUCK_EN", rot=0)
Rr("R2", (PX + 78, PY + 20), "20k", "20K", "BUCK_EN", "GND", rot=0)
b.add("U1", "Regulator_Switching", "LMR36510ADDA", (PX + 105, PY + 5), value="LMR36510ADDA",
      fp="Package_SO:Texas_HTSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias",
      nets={2: "VIN", 3: "BUCK_EN", 6: "BUCK_VCC", 1: "GND", 9: "GND", 7: "BUCK_BOOT", 8: "BUCK_SW", 5: "BUCK_FB", 4: "NC"},
      fields={"Manufacturer": "Texas Instruments", "MPN": "LMR36510ADDAR"})
C("C4", (PX + 95, PY + 25), "1u", "BUCK_VCC", "GND", fp=C0603, mpn="CL10A105KB8NNNC")
C("C5", (PX + 125, PY - 5), "100n", "BUCK_BOOT", "BUCK_SW", rot=90, fp=C0603, mpn="CL10B104KB8NNNC")
b.add("L1", "Device", "L", (PX + 140, PY + 5), rot=90, value="22u 1.7A", fp="Inductor_SMD:L_Bourns_SRN6045TA",
      nets={1: "BUCK_SW", 2: "+5V3"}, fields={"Manufacturer": "Bourns", "MPN": "SRN6045TA-220M"})
Rr("R3", (PX + 152, PY + 12), "100k", "100K", "+5V3", "BUCK_FB")
Rr("R4", (PX + 152, PY + 25), "23.2k", "23K2", "BUCK_FB", "GND")
C("C6", (PX + 162, PY + 12), "22u 16V", "+5V3", "GND", fp=C1206, mpn="CL31A226KOHNNNE")
C("C7", (PX + 170, PY + 12), "22u 16V", "+5V3", "GND", fp=C1206, mpn="CL31A226KOHNNNE")
b.add("D3", "Diode", "SS34", (PX + 185, PY + 5), rot=180, value="SS34", fp="Diode_SMD:D_SMA",
      nets={2: "+5V3", 1: "+5V"}, fields={"Manufacturer": "onsemi", "MPN": "SS34"})
b.add("D4", "Diode", "SS34", (PX + 185, PY + 25), rot=180, value="SS34", fp="Diode_SMD:D_SMA",
      nets={2: "VBUS", 1: "+5V"}, fields={"Manufacturer": "onsemi", "MPN": "SS34"})
Cv("C8", (PX + 200, PY + 15), C22U, "+5V", "GND")

QX, QY = 260, 45
b.note("5 V -> 3.3 V / 2 A buck (TLV62569) | VDDA filter | RTC backup (CR1220 + BAT54C)", (QX - 5, QY - 18), size=2, bold=True)
b.add("U2", "Regulator_Switching", "TLV62569DBV", (QX + 20, QY + 5), value="TLV62569DBV",
      nets={4: "+5V", 1: "+5V", 2: "GND", 3: "3V3_SW", 5: "3V3_FB"},
      fields={"Manufacturer": "Texas Instruments", "MPN": "TLV62569DBVR"})
Cv("C9", (QX, QY + 15), C10U, "+5V", "GND")
b.add("L2", "Device", "L", (QX + 40, QY + 5), rot=90, value="2.2u", fp="Inductor_SMD:L_Taiyo-Yuden_NR-30xx",
      nets={1: "3V3_SW", 2: "+3V3"}, fields={"Manufacturer": "Taiyo Yuden", "MPN": "NR3015T2R2M"})
Rr("R5", (QX + 52, QY + 12), "453k", "453K", "+3V3", "3V3_FB")
Rr("R6", (QX + 52, QY + 25), "100k", "100K", "3V3_FB", "GND")
C("C10", (QX + 45, QY + 18), "22p", "+3V3", "3V3_FB", mpn="CL05C220JB5NNNC")
Cv("C11", (QX + 62, QY + 15), C22U, "+3V3", "GND")
Cv("C12", (QX + 70, QY + 15), C22U, "+3V3", "GND")
b.add("FB1", "Device", "FerriteBead_Small", (QX + 90, QY + 5), rot=90, value="600R@100MHz", fp="Inductor_SMD:L_0603_1608Metric",
      nets={1: "+3V3", 2: "+3V3A"}, fields={"Manufacturer": "Murata", "MPN": "BLM18KG601SN1D"})
Cv("C13", (QX + 100, QY + 15), C1U, "+3V3A", "GND")
C("C14", (QX + 107, QY + 15), "100n", "+3V3A", "GND")
b.add("BT1", "Device", "Battery_Cell", (QX + 140, QY + 20), value="CR1220", fp="Battery:BatteryHolder_Keystone_3001_1x12mm",
      nets={1: "VBAT_CELL", 2: "GND"}, fields={"Manufacturer": "Keystone", "MPN": "3001"})
b.add("D5", "Diode", "BAT54C", (QX + 140, QY), value="BAT54C", fp="Package_TO_SOT_SMD:SOT-23",
      nets={1: "+3V3", 2: "VBAT_CELL", 3: "VBAT"}, fields={"Manufacturer": "Nexperia", "MPN": "BAT54C,215"})
C("C15", (QX + 160, QY + 15), "100n", "VBAT", "GND")

# ====================================================================== MCU
MX, MY = 300, 235
b.note("STM32H743ZIT6 - 480 MHz Cortex-M7, LQFP-144: FMC SDRAM, LTDC RGB565, QUADSPI, FDCAN2, USART2 (RS-485), USB FS",
       (MX - 60, MY - 108), size=2, bold=True)
MCU_SIG = {
    # FMC 16-bit SDRAM (bank 1)
    "PD14": "SD_D0", "PD15": "SD_D1", "PD0": "SD_D2", "PD1": "SD_D3", "PE7": "SD_D4", "PE8": "SD_D5", "PE9": "SD_D6",
    "PE10": "SD_D7", "PE11": "SD_D8", "PE12": "SD_D9", "PE13": "SD_D10", "PE14": "SD_D11", "PE15": "SD_D12",
    "PD8": "SD_D13", "PD9": "SD_D14", "PD10": "SD_D15",
    "PF0": "SD_A0", "PF1": "SD_A1", "PF2": "SD_A2", "PF3": "SD_A3", "PF4": "SD_A4", "PF5": "SD_A5", "PF12": "SD_A6",
    "PF13": "SD_A7", "PF14": "SD_A8", "PF15": "SD_A9", "PG0": "SD_A10", "PG1": "SD_A11", "PG2": "SD_A12",
    "PG4": "SD_BA0", "PG5": "SD_BA1", "PG8": "SD_CLK_MCU", "PG15": "SD_NCAS", "PF11": "SD_NRAS", "PA7": "SD_NWE",
    "PC5": "SD_CKE", "PC4": "SD_NE0", "PE0": "SD_NBL0", "PE1": "SD_NBL1",
    # LTDC RGB565
    "PG7": "LCD_CLK_MCU", "PC6": "LCD_HSYNC", "PA4": "LCD_VSYNC", "PF10": "LCD_DE",
    "PB0": "LCD_R3", "PA5": "LCD_R4", "PA9": "LCD_R5", "PA8": "LCD_R6", "PG6": "LCD_R7",
    "PA6": "LCD_G2", "PG10": "LCD_G3", "PB10": "LCD_G4", "PB11": "LCD_G5", "PC7": "LCD_G6", "PD3": "LCD_G7",
    "PG11": "LCD_B3", "PG12": "LCD_B4", "PA3": "LCD_B5", "PB8": "LCD_B6", "PB9": "LCD_B7",
    # QUADSPI bank 1
    "PB2": "QSPI_CLK", "PB6": "QSPI_NCS", "PF8": "QSPI_IO0", "PF9": "QSPI_IO1", "PF7": "QSPI_IO2", "PF6": "QSPI_IO3",
    # USB FS, SWD
    "PA11": "USB_DM", "PA12": "USB_DP", "PA13": "SWDIO", "PA14": "SWCLK", "PB3": "SWO",
    # touch (capacitive GT911 on I2C4, resistive 4-wire on ADC1)
    "PD12": "TP_SCL", "PD13": "TP_SDA", "PD11": "TP_INT", "PG3": "TP_RST",
    "PA0": "TP_XP", "PA1": "TP_YP", "PC0": "TP_XM", "PC1": "TP_YM",
    # fieldbus
    "PB12": "CAN_RX", "PB13": "CAN_TX", "PG9": "CAN_S", "PD5": "RS485_TX", "PD6": "RS485_RX", "PD4": "RS485_DE",
    # HMI misc
    "PC8": "BL_PWM", "PE5": "BUZZER", "PE2": "LED1", "PE3": "LED2", "PC13": "USER_BTN", "PE4": "LCD_DISP",
    "PB14": "DBG_TX", "PB15": "DBG_RX",
    "PH0": "HSE_IN", "PH1": "HSE_OUT", "PC14": "LSE_IN", "PC15": "LSE_OUT",
    # power / control
    "NRST": "NRST", "BOOT0": "BOOT0", "VREF+": "+3V3A", "PDR_ON": "+3V3",
}
mcu_nets = {}
for num, pname, ptype in h7["units"][1]:
    if pname in MCU_SIG:
        mcu_nets[num] = MCU_SIG[pname]
    elif pname == "VDD" or pname == "VDD33_USB":
        mcu_nets[num] = "+3V3"
    elif pname in ("VSS", "VSSA"):
        mcu_nets[num] = "GND"
    elif pname == "VDDA":
        mcu_nets[num] = "+3V3A"
    elif pname == "VBAT":
        mcu_nets[num] = "VBAT"
    elif pname == "VCAP":
        mcu_nets[num] = "VCAP1" if num == "71" else "VCAP2"
    else:
        mcu_nets[num] = "NC"
b.add("U3", "MCU_ST_STM32H7", "STM32H743ZITx", (MX, MY), value="STM32H743ZIT6", fp="Package_QFP:LQFP-144_20x20mm_P0.5mm",
      nets=mcu_nets, fields={"Manufacturer": "STMicroelectronics", "MPN": "STM32H743ZIT6"})
# decoupling: one 100 nF per VDD pin pair + bulk; VCAP 2.2 uF each
DX, DY = 165, 150
b.note("MCU decoupling: 100 nF at each VDD pin, 4.7 uF bulk, 2 x 2.2 uF VCAP (core LDO)", (DX - 5, DY - 10), size=1.5, bold=True)
for i in range(10):
    C(f"C{20 + i}", (DX + 7.62 * i, DY), "100n", "+3V3", "GND")
Cv("C30", (DX + 76.2, DY), C47U, "+3V3", "GND")
C("C39", (DX + 83.82, DY), "100n", "+3V3", "GND")
C("C31", (DX, DY + 25), "2.2u", "VCAP1", "GND", mpn="CL05A225MQ5NSNC")
C("C32", (DX + 7.62, DY + 25), "2.2u", "VCAP2", "GND", mpn="CL05A225MQ5NSNC")
C("C33", (DX + 15.24, DY + 25), "100n", "+3V3A", "GND")
# reset, boot, crystals
C("C34", (DX + 30, DY + 25), "100n", "NRST", "GND")
b.add("SW1", "Switch", "SW_Push", (DX + 45, DY + 20), rot=90, value="RESET", fp="Button_Switch_SMD:SW_SPST_B3U-1000P",
      nets={1: "NRST", 2: "GND"}, fields={"Manufacturer": "Omron", "MPN": "B3U-1000P"})
Rr("R7", (DX + 60, DY + 25), "10k", "10K", "BOOT0", "GND")
b.add("Y1", "Device", "Crystal_GND24", (DX + 20, DY + 60), value="25MHz CL10pF", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
      nets={1: "HSE_IN", 3: "HSE_OUT", 2: "GND", 4: "GND"}, fields={"Manufacturer": "Abracon", "MPN": "ABM8-25.000MHZ-10-B1U-T"})
C("C35", (DX + 10, DY + 72), "12p", "HSE_IN", "GND", mpn="CL05C120JB5NNNC")
C("C36", (DX + 30, DY + 72), "12p", "HSE_OUT", "GND", mpn="CL05C120JB5NNNC")
b.add("Y2", "Device", "Crystal", (DX + 20, DY + 100), value="32.768kHz CL7pF", fp="Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm",
      nets={1: "LSE_IN", 2: "LSE_OUT"}, fields={"Manufacturer": "Abracon", "MPN": "ABS06-32.768KHZ-7-T"})
C("C37", (DX + 10, DY + 110), "10p", "LSE_IN", "GND", mpn="CL05C100JB5NNNC")
C("C38", (DX + 30, DY + 110), "10p", "LSE_OUT", "GND", mpn="CL05C100JB5NNNC")

# ====================================================================== SDRAM + QSPI flash
SX, SY = 425, 175
b.note("32 MB SDRAM (16M x 16, 133 MHz part, run at 100 MHz) on FMC bank 1 - frame buffers", (SX - 30, SY - 45), size=2, bold=True)
sd = {"20": "SD_BA0", "21": "SD_BA1", "19": "SD_NE0", "37": "SD_CKE", "38": "SD_CLK", "15": "SD_NBL1", "39": "SD_NBL0",
      "16": "SD_NWE", "17": "SD_NCAS", "18": "SD_NRAS", "40": "NC"}
addr_pins = {"23": 0, "24": 1, "25": 2, "26": 3, "29": 4, "30": 5, "31": 6, "32": 7, "33": 8, "34": 9, "22": 10, "35": 11, "36": 12}
for pn, a in addr_pins.items():
    sd[pn] = f"SD_A{a}"
# Data bits are wired for a planar layout: any permutation inside a byte lane is invisible to software, and the
# two lanes are swapped together with their masks (FMC D8-15 + NBL1 -> SDRAM DQ0-7 + DQML, FMC D0-7 + NBL0 -> DQ8-15 + DQMH).
DQ_MAP = {"13": 8, "11": 9, "10": 10, "8": 11, "7": 12, "5": 13, "4": 14, "2": 15,
          "42": 4, "44": 5, "45": 6, "47": 7, "53": 0, "51": 1, "50": 2, "48": 3}
for pn, bit in DQ_MAP.items():
    sd[pn] = f"SD_D{bit}"
for pn in ("1", "14", "27", "3", "9", "43", "49"):
    sd[pn] = "+3V3"
for pn in ("28", "41", "54", "6", "12", "46", "52"):
    sd[pn] = "GND"
b.add("U4", "Memory_RAM", "MT48LC16M16A2P", (SX, SY), value="MT48LC16M16A2P-6A", fp="Package_SO:TSOP-II-54_22.2x10.16mm_P0.8mm",
      nets=sd, fields={"Manufacturer": "Micron", "MPN": "MT48LC16M16A2P-6A:G"})
Rr("R8", (SX - 40, SY + 50), "22", "22R", "SD_CLK_MCU", "SD_CLK", rot=90)
for i in range(7):
    C(f"C{40 + i}", (SX - 30 + 7.62 * i, SY + 60), "100n", "+3V3", "GND")
Cv("C47", (SX + 25, SY + 60), C10U, "+3V3", "GND")

FX, FY = 425, 280
b.note("16 MB QUADSPI NOR (code / assets, memory-mapped XIP)", (FX - 30, FY - 15), size=2, bold=True)
b.add("U5", "Memory_Flash", "W25Q128JVS", (FX, FY), value="W25Q128JVSIQ", fp="Package_SO:SOIC-8_5.3x5.3mm_P1.27mm",
      nets={1: "QSPI_NCS", 6: "QSPI_CLK", 5: "QSPI_IO0", 2: "QSPI_IO1", 3: "QSPI_IO2", 7: "QSPI_IO3", 8: "+3V3", 4: "GND"},
      fields={"Manufacturer": "Winbond", "MPN": "W25Q128JVSIQ"})
Rr("R9", (FX - 25, FY - 5), "10k", "10K", "+3V3", "QSPI_NCS")
C("C48", (FX + 20, FY), "100n", "+3V3", "GND")

# ====================================================================== display + touch
JX, JY = 540, 190
b.note("40-pin RGB TFT FPC (0.5 mm, 4.3\"-7\" 480x272 / 800x480 panels), RGB565: unused LSBs to GND", (JX - 70, JY - 60), size=2, bold=True)
fpc = {1: "BL_K", 2: "BL_A", 3: "GND", 4: "+3V3", 29: "GND", 30: "LCD_CLK", 31: "LCD_DISP", 32: "LCD_HSYNC", 33: "LCD_VSYNC",
       34: "LCD_DE", 35: "NC", 36: "GND", 37: "TP_XP", 38: "TP_YM", 39: "TP_XM", 40: "TP_YP", "MP": "GND"}
for k in range(8):
    fpc[5 + k] = f"LCD_R{k}" if k >= 3 else "GND"
    fpc[13 + k] = f"LCD_G{k}" if k >= 2 else "GND"
    fpc[21 + k] = f"LCD_B{k}" if k >= 3 else "GND"
b.add("J1", "Connector_Generic_MountingPin", "Conn_01x40_MountingPin", (JX, JY), value="LCD RGB 40p",
      fp="Connector_FFC-FPC:Hirose_FH12-40S-0.5SH_1x40-1MP_P0.50mm_Horizontal", nets=fpc,
      fields={"Manufacturer": "Hirose", "MPN": "FH12-40S-0.5SH(55)"})
Rr("R10", (JX - 45, JY + 75), "22", "22R", "LCD_CLK_MCU", "LCD_CLK", rot=90)
Rr("R11", (JX - 30, JY + 75), "10k", "10K", "LCD_DISP", "GND")

TX, TY = 540, 300
b.note("Capacitive touch (GT911) 6-pin FPC - I2C4 + INT + RST", (TX - 60, TY - 12), size=2, bold=True)
b.add("J2", "Connector_Generic_MountingPin", "Conn_01x06_MountingPin", (TX, TY), value="CTP 6p",
      fp="Connector_FFC-FPC:Hirose_FH12-6S-0.5SH_1x06-1MP_P0.50mm_Horizontal",
      nets={1: "+3V3", 2: "TP_SCL", 3: "TP_SDA", 4: "TP_INT", 5: "TP_RST", 6: "GND", "MP": "GND"},
      fields={"Manufacturer": "Hirose", "MPN": "FH12-6S-0.5SH(55)"})
Rr("R12", (TX - 21, TY - 5), "2.2k", "2K2", "+3V3", "TP_SCL")
Rr("R13", (TX - 28, TY - 5), "2.2k", "2K2", "+3V3", "TP_SDA")
Rr("R14", (TX - 35, TY - 5), "10k", "10K", "+3V3", "TP_RST")
C("C49", (TX - 45, TY - 5), "100n", "+3V3", "GND")

BX, BY = 440, 345
b.note("Backlight: TPS61165 boost, constant current I = 0.2 V / R_SET (10 R -> 20 mA), PWM dimming on CTRL", (BX - 30, BY - 15), size=2, bold=True)
b.add("U6", "Driver_LED", "TPS61165DBV", (BX, BY), value="TPS61165DBV",
      nets={1: "+5V", 2: "BL_PWM", 5: "BL_COMP", 4: "GND", 3: "BL_SW", 6: "BL_FB"},
      fields={"Manufacturer": "Texas Instruments", "MPN": "TPS61165DBVR"})
Cv("C50", (BX - 20, BY + 12), C47U, "+5V", "GND")
Rr("R15", (BX - 12, BY + 20), "100k", "100K", "BL_PWM", "GND")
C("C51", (BX + 12, BY + 25), "220n", "BL_COMP", "GND", mpn="CL05B224KO5NNNC")
b.add("L3", "Device", "L", (BX + 25, BY - 5), rot=90, value="10u", fp="Inductor_SMD:L_Taiyo-Yuden_NR-30xx",
      nets={1: "BL_SW", 2: "BL_SW2"}, fields={"Manufacturer": "Taiyo Yuden", "MPN": "NR3015T100M"})
b.add("D6", "Diode", "MBR0540", (BX + 40, BY - 5), rot=180, value="MBR0540", fp="Diode_SMD:D_SOD-123",
      nets={2: "BL_SW2", 1: "BL_A"}, fields={"Manufacturer": "onsemi", "MPN": "MBR0540T1G"})
C("C52", (BX + 52, BY + 5), "1u 50V", "BL_A", "GND", fp=C0805, mpn="GRM21BR71H105KA12L", maker="Murata")
Rr("R16", (BX + 62, BY + 12), "10", "10R", "BL_FB", "GND")
b.add("R17", "Device", "R", (BX + 70, BY), value="0", fp=R0402, nets={1: "BL_K", 2: "BL_FB"}, fields=R4("0R"))

# ====================================================================== USB-C
UX, UY = 40, 160
b.note("USB-C device (FS, firmware update / config) + ESD; VBUS also powers the board on the bench", (UX - 15, UY - 25), size=2, bold=True)
b.add("J3", "Connector", "USB_C_Receptacle_USB2.0_16P", (UX, UY), value="USB-C", fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
      nets={"S1": "GND", "A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
            "A5": "CC1", "B5": "CC2", "A7": "USB_DM", "B7": "USB_DM", "A6": "USB_DP", "B6": "USB_DP", "A8": "NC", "B8": "NC"},
      fields={"Manufacturer": "Korean Hroparts", "MPN": "TYPE-C-31-M-12"})
Rr("R18", (UX + 22.86, UY + 20.32), "5.1k", "5K1", "CC1", "GND")
Rr("R19", (UX + 30.48, UY + 20.32), "5.1k", "5K1", "CC2", "GND")
b.add("U7", "Power_Protection", "USBLC6-2SC6", (UX + 55, UY - 2.54), value="USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6",
      nets={1: "USB_DP", 6: "USB_DP", 3: "USB_DM", 4: "USB_DM", 5: "VBUS", 2: "GND"},
      fields={"Manufacturer": "STMicroelectronics", "MPN": "USBLC6-2SC6"})
Cv("C53", (UX + 75, UY + 10), C10U, "VBUS", "GND")

# ====================================================================== field bus: terminal, CAN-FD, RS-485
KX, KY = 40, 270
b.note("Field terminal (Phoenix MPT 2.54): 24 V, GND, CAN H/L, RS-485 A/B", (KX - 15, KY - 20), size=2, bold=True)
b.add("J4", "Connector", "Screw_Terminal_01x06", (KX, KY), value="24V CAN RS485",
      fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MPT-0,5-6-2.54_1x06_P2.54mm_Horizontal",
      nets={1: "VIN_RAW", 2: "GND", 3: "CANH", 4: "CANL", 5: "RS485_A", 6: "RS485_B"},
      fields={"Manufacturer": "Phoenix Contact", "MPN": "1725698"})
CX, CY = 110, 255
b.note("CAN-FD transceiver (TJA1051T/3, 5 Mbit/s, VIO = 3.3 V)", (CX - 15, CY - 15), size=1.5, bold=True)
b.add("U8", "Interface_CAN_LIN", "TJA1051T-3", (CX, CY), value="TJA1051T/3",
      nets={1: "CAN_TX", 4: "CAN_RX", 5: "+3V3", 8: "CAN_S", 3: "+5V", 2: "GND", 7: "CANH", 6: "CANL"},
      fields={"Manufacturer": "NXP", "MPN": "TJA1051T/3/1J"})
C("C54", (CX - 20, CY - 10), "100n", "+5V", "GND")
C("C55", (CX - 13, CY - 10), "100n", "+3V3", "GND")
Rr("R20", (CX - 20, CY + 15), "10k", "10K", "CAN_S", "GND")
b.add("D7", "Power_Protection", "NUP2105L", (CX + 30, CY + 15), value="NUP2105L", fp="Package_TO_SOT_SMD:SOT-23",
      nets={1: "CANH", 2: "CANL", 3: "GND"}, fields={"Manufacturer": "onsemi", "MPN": "NUP2105LT1G"})
Rr("R21", (CX + 45, CY - 5), "120", "120R", "CANH", "CAN_TERM", fp=R0603, fields=R(0, "120R"))
RX_, RY_ = 110, 320
b.note("RS-485 half duplex (THVD1450, 3.3 V, +/-18 kV IEC ESD); DE and /RE tied, DE pulled low", (RX_ - 15, RY_ - 15), size=1.5, bold=True)
b.add("U9", "Interface_UART", "THVD1450D", (RX_, RY_), value="THVD1450D",
      nets={1: "RS485_RX", 2: "RS485_DE", 3: "RS485_DE", 4: "RS485_TX", 8: "+3V3", 5: "GND", 6: "RS485_A", 7: "RS485_B"},
      fields={"Manufacturer": "Texas Instruments", "MPN": "THVD1450DR"})
C("C56", (RX_ - 20, RY_ - 10), "100n", "+3V3", "GND")
Rr("R22", (RX_ - 20, RY_ + 15), "10k", "10K", "RS485_DE", "GND")
b.add("D8", "Device", "D_TVS_Dual_AAC", (RX_ + 30, RY_ + 15), value="SM712", fp="Package_TO_SOT_SMD:SOT-23",
      nets={1: "RS485_A", 2: "RS485_B", 3: "GND"}, fields={"Manufacturer": "Semtech", "MPN": "SM712.TCT"})
Rr("R23", (RX_ + 45, RY_ - 5), "120", "120R", "RS485_A", "RS485_TERM", fp=R0603, fields=R(0, "120R"))
b.add("SW2", "Switch", "SW_DIP_x02", (RX_ + 70, (CY + RY_) / 2), value="TERM CAN/485",
      fp="Button_Switch_SMD:SW_DIP_SPSTx02_Slide_Omron_A6H-2101_W6.15mm_P1.27mm",
      nets={1: "CAN_TERM", 4: "CANL", 2: "RS485_TERM", 3: "RS485_B"}, fields={"Manufacturer": "Omron", "MPN": "A6H-2101"})

# ====================================================================== HMI misc: LEDs, button, buzzer, debug
HX, HY = 200, 365
b.note("Status LEDs, user button, buzzer, debug UART, SWD (Tag-Connect)", (HX - 10, HY - 15), size=2, bold=True)
for i, (rl, dl, net, colour, mpn, rv, code) in enumerate([
        ("R24", "D9", "LED1", "GREEN", "19-217/GHC-YR1S2/3T", "1k", "1K"),
        ("R25", "D10", "LED2", "YELLOW", "19-217/Y5C-AM1N2VY/3T", "1k", "1K"),
        ("R26", "D11", "+3V3", "RED", "19-217/R6C-AL1M2VY/3T", "2.2k", "2K2")]):
    x = HX + 12.7 * i
    Rr(rl, (x, HY), rv, code, net, f"LED_{colour}_A")
    b.add(dl, "Device", "LED", (x, HY + 15), rot=90, value=colour.lower(), fp="LED_SMD:LED_0603_1608Metric",
          nets={2: f"LED_{colour}_A", 1: "GND"}, fields={"Manufacturer": "Everlight", "MPN": mpn})
b.add("SW3", "Switch", "SW_Push", (HX + 50, HY + 5), rot=90, value="USER", fp="Button_Switch_SMD:SW_SPST_B3U-1000P",
      nets={1: "+3V3", 2: "USER_BTN"}, fields={"Manufacturer": "Omron", "MPN": "B3U-1000P"})
Rr("R27", (HX + 58, HY + 18), "10k", "10K", "USER_BTN", "GND")
b.add("BZ1", "Device", "Buzzer", (HX + 85, HY), value="CMT-8504", fp="Buzzer_Beeper:MagneticBuzzer_CUI_CMT-8504-100-SMT",
      nets={1: "+3V3", 2: "BUZZ_N"}, fields={"Manufacturer": "CUI Devices", "MPN": "CMT-8504-100-SMT-TR"})
b.add("D12", "Diode", "1N4148W", (HX + 75, HY + 2.54), rot=270, value="1N4148W", fp="Diode_SMD:D_SOD-123",
      nets={1: "+3V3", 2: "BUZZ_N"}, fields={"Manufacturer": "Diodes Inc", "MPN": "1N4148W-7-F"})
b.add("Q1", "Transistor_FET", "AO3400A", (HX + 73.66, HY + 18), value="AO3400A", fp="Package_TO_SOT_SMD:SOT-23",
      nets={1: "BUZZER", 2: "GND", 3: "BUZZ_N"}, fields={"Manufacturer": "Alpha & Omega", "MPN": "AO3400A"})
Rr("R28", (HX + 62, HY + 28), "100k", "100K", "BUZZER", "GND")
SH4 = "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"
b.add("J5", "Connector_Generic_MountingPin", "Conn_01x04_MountingPin", (HX + 115, HY + 5), value="DEBUG UART", fp=SH4,
      nets={1: "+3V3", 2: "DBG_TX", 3: "DBG_RX", 4: "GND", "MP": "GND"}, fields={"Manufacturer": "JST", "MPN": "SM04B-SRSS-TB(LF)(SN)"})
b.add("J6", "Connector", "Conn_ARM_SWD_TagConnect_TC2030-NL", (HX + 145, HY + 5), value="TC2030-NL SWD",
      fp="Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical",
      nets={1: "+3V3", 2: "SWDIO", 3: "NRST", 4: "SWCLK", 5: "GND", 6: "SWO"})
for i in range(4):
    b.add(f"H{i + 1}", "Mechanical", "MountingHole", (HX + 180 + 12.7 * i, HY + 5), value="M3", fp="MountingHole:MountingHole_3.2mm_M3")
b.add_flags(["VIN_RAW", "VIN", "VBUS", "GND", "+5V3", "+5V", "+3V3", "+3V3A", "VBAT"], (HX + 30, HY + 32))

# ====================================================================== local wiring inside blocks
LINKS = [("D1", 1, "F1", 1), ("R1", 2, "R2", 1), ("U1", 3, "R1", 2), ("C4", 1, "U1", 6), ("C5", 1, "U1", 7),
         ("U1", 8, "L1", 1), ("R3", 2, "R4", 1), ("U1", 5, "R4", 1),
         ("U2", 3, "L2", 1), ("R5", 2, "R6", 1), ("U2", 5, "R6", 1), ("C10", 2, "R5", 2), ("C5", 2, "L1", 1),
         ("BT1", 1, "D5", 2),
         ("C35", 1, "Y1", 1), ("C36", 1, "Y1", 3), ("C37", 1, "Y2", 1), ("C38", 1, "Y2", 2), ("SW1", 1, "C34", 1),
         ("R9", 2, "U5", 1), ("R12", 2, "J2", 2), ("R13", 2, "J2", 3), ("R14", 2, "J2", 5),
         ("D7", 1, "U8", 7), ("D7", 2, "U8", 6), ("D8", 1, "U9", 6), ("D8", 2, "U9", 7),
         ("J3", "A7", "J3", "B7"), ("J3", "A6", "J3", "B6"),
         ("U6", 5, "C51", 1), ("U6", 3, "L3", 1), ("L3", 2, "D6", 2), ("D6", 1, "C52", 1), ("U6", 6, "R16", 1), ("R17", 2, "R16", 1),
         ("U6", 2, "R15", 1),
         ("U8", 8, "R20", 1), ("U9", 2, "U9", 3), ("U9", 2, "R22", 1),
         ("D9", 2, "R24", 2), ("D10", 2, "R25", 2), ("D11", 2, "R26", 2), ("SW3", 2, "R27", 1),
         ("BZ1", 2, "D12", 2), ("Q1", 3, "D12", 2), ("Q1", 1, "R28", 1)]
LINK_FAIL = []
for a, pa, c, pc in LINKS:
    try:
        b.link((a, pa), (c, pc))
    except Exception as exc:
        LINK_FAIL.append((a, pa, c, pc, str(exc)[:140]))
