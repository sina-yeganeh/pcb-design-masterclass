# Project 09 placement: fixed key parts + spiral placement of the satellites near the pads they serve
import math
import numpy as np

BX0, BY0, BX1, BY1 = 100.0, 100.0, 215.0, 172.0
OUTLINE9 = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
MCX, MCY = 150.0, 132.0


def rot_pt(x, y, rot):
    t = math.radians(rot)
    return (x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t))


def rbbox(bb, rot):
    pts = [rot_pt(x, y, rot) for x, y in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3]))]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def mcu_pin(n):
    if n <= 36:
        return (MCX - 10.662, MCY - 8.75 + (n - 1) * 0.5)
    if n <= 72:
        return (MCX - 8.75 + (n - 37) * 0.5, MCY + 10.662)
    if n <= 108:
        return (MCX + 10.662, MCY + 8.75 - (n - 73) * 0.5)
    return (MCX + 8.75 - (n - 109) * 0.5, MCY - 10.662)


def inward(n, d):
    x, y = mcu_pin(n)
    if n <= 36:
        return (x + d, y)
    if n <= 72:
        return (x, y - d)
    if n <= 108:
        return (x - d, y)
    return (x, y + d)


KEY9 = {
    "U3": (MCX, MCY, 0, "F"),
    "U4": (150.0, 158.5, 270, "F"),
    "J1": (155.0, 105.4, 180, "F"),
    "J2": (181.0, 105.4, 180, "F"),
    "J3": (210.85, 114.0, 90, "F"),
    "J4": (210.0, 163.0, 90, "F"),
    "U1": (184.0, 161.0, 0, "F"),
    "L1": (193.0, 153.5, 0, "F"),
    "D1": (203.0, 168.2, 0, "F"),
    "F1": (196.0, 168.2, 180, "F"),
    "D2": (190.5, 167.6, 0, "F"),
    "D3": (184.0, 148.5, 180, "F"),
    "D4": (199.0, 120.0, 90, "F"),
    "U2": (176.0, 147.5, 0, "F"),
    "L2": (170.5, 147.5, 90, "F"),
    "U6": (171.5, 114.0, 0, "F"),
    "L3": (176.0, 118.0, 0, "F"),
    "D6": (176.0, 122.0, 180, "F"),
    "U7": (202.5, 112.0, 0, "F"),
    "U8": (200.0, 147.0, 90, "F"),
    "U9": (200.0, 136.0, 90, "F"),
    "SW2": (194.0, 141.5, 0, "F"),
    "U5": (128.0, 142.0, 90, "F"),
    "Y1": (134.0, 136.0, 0, "F"),
    "Y2": (134.2, 126.0, 0, "F"),
    "J5": (104.5, 141.0, 270, "F"),
    "J6": (109.0, 112.0, 0, "F"),
    "SW1": (107.0, 152.0, 0, "F"),
    "SW3": (107.0, 158.5, 0, "F"),
    "BZ1": (113.0, 164.0, 0, "F"),
    "BT1": (118.0, 129.0, 0, "B"),
    "H1": (104.0, 104.0, 0, "F"),
    "H2": (211.0, 104.0, 0, "F"),
    "H3": (104.0, 168.0, 0, "F"),
    "H4": (125.0, 168.0, 0, "F"),
}
# bottom-side decoupling directly inside the MCU pin ring / under the SDRAM
DECAP_TARGET = {
    "C20": (17, "B"), "C21": (30, "B"), "C22": (39, "B"), "C23": (52, "B"), "C24": (62, "B"), "C25": (72, "B"),
    "C26": (84, "B"), "C27": (95, "B"), "C28": (108, "B"), "C29": (121, "B"), "C30": (131, "B"), "C39": (144, "B"),
    "C31": (71, "B"), "C32": (106, "B"), "C33": (32, "B"), "C13": (33, "B"), "C15": (6, "B"), "C34": (25, "B"),
}
TARGET9 = {}
for ref, (pin, side) in DECAP_TARGET.items():
    x, y = inward(pin, 3.2)
    TARGET9[ref] = (x, y, side)
# SDRAM supply pins (rot 270): pin p on top row at x = cx + 10.4 - 0.8*(p-1); bottom row p>=28 at x = cx - 10.4 + 0.8*(p-28)
SDX, SDY = 150.0, 158.5
for ref, p in zip(["C40", "C41", "C42", "C43", "C44", "C45", "C46"], [1, 3, 9, 14, 27, 43, 49]):
    x = SDX + 10.4 - 0.8 * (p - 1) if p <= 27 else SDX - 10.4 + 0.8 * (p - 28)
    y = SDY - 3.0 if p <= 27 else SDY + 3.0
    TARGET9[ref] = (x, y, "B")
TARGET9["C47"] = (SDX, SDY, "B")
TARGET9["FB1"] = (MCX - 14.5, MCY + 9.5, "F")
TARGET9["C14"] = (MCX - 14.5, MCY + 11.5, "F")
TARGET9["D5"] = (126.0, 121.0, "F")
TARGET9["R7"] = inward(138, -3.0) + ("F",)
TARGET9["R8"] = (MCX + 10.0, MCY + 13.5, "F")       # SDCLK series resistor between PG8 and the SDRAM
TARGET9["R10"] = (MCX + 13.5, MCY - 13.0, "F")      # LCD clock series resistor near PG7 / the FPC
TARGET9["R9"] = (124.0, 138.0, "F")
POWER9 = {"GND", "+3V3", "+5V", "+3V3A", "VBUS", "VIN", "+5V3", "VBAT"}


def is_pwr9(net):
    return net in POWER9 or net.lstrip("/") in POWER9


fp_cache9 = globals().get('fp_cache9', {})


def fp_pads9(fp):
    if fp not in fp_cache9:
        fp_cache9[fp] = [(str(p[0]), p[2][0], p[2][1]) for p in footprint_pads(fp)]
    return fp_cache9[fp]


pin_net9 = {}
for net_name, members in nets9.items():
    for ref, num in members:
        pin_net9.setdefault(ref, {})[num] = net_name


def pads_world9(ref, x, y, rot, side):
    out = []
    for num, px, py in fp_pads9(parts9[ref]["footprint"]):
        dx, dy = rot_pt(px, py, rot)
        if side == "B":
            dy = -dy
        out.append((num, pin_net9.get(ref, {}).get(num), (x + dx, y + dy)))
    return out


def place_all9(key, targets, margin=0.2):
    placed = {}
    rects = {"F": [], "B": []}

    def rect_of(ref, x, y, rot, m):
        bb = rbbox(bbox_cache9[parts9[ref]["footprint"]], rot)
        return (x + bb[0] - m, y + bb[1] - m, x + bb[2] + m, y + bb[3] + m)

    def free(r_, side):
        if r_[0] < BX0 + 0.5 or r_[1] < BY0 + 0.5 or r_[2] > BX1 - 0.5 or r_[3] > BY1 - 0.5:
            return False
        return all(not (r_[0] < o[2] and r_[2] > o[0] and r_[1] < o[3] and r_[3] > o[1]) for _, o in rects[side])

    def add(ref, x, y, rot, side):
        placed[ref] = (x, y, rot, side)
        r_ = rect_of(ref, x, y, rot, margin)
        tht = tht_cache9[parts9[ref]["footprint"]]
        for s_ in (("F", "B") if tht else (side,)):
            rects[s_].append((ref, r_))

    for ref, (x, y, rot, side) in key.items():
        add(ref, x, y, rot, side)
    todo = [r for r in parts9 if r not in placed]
    # explicit targets first
    order = [r for r in todo if r in targets] + [r for r in todo if r not in targets]
    failed = []
    for rounds in range(4):
        progress = False
        for ref in list(order):
            if ref in targets:
                tx, ty, side = targets[ref]
            else:
                sig = {n for n in pin_net9.get(ref, {}).values() if not is_pwr9(n)}
                pts = []
                for r2, (x2, y2, rot2, s2) in placed.items():
                    for num, net, at in pads_world9(r2, x2, y2, rot2, s2):
                        if net in sig:
                            pts.append(at)
                if not pts:
                    continue
                tx, ty = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                side = "F"
            spot = None
            for rad in np.arange(0, 22, 0.25):
                n_ang = max(1, int(2 * math.pi * rad / 0.25))
                for k in range(n_ang):
                    a = 2 * math.pi * k / n_ang
                    x, y = round(tx + rad * math.cos(a), 2), round(ty + rad * math.sin(a), 2)
                    for rot in (0, 90):
                        if free(rect_of(ref, x, y, rot, margin), side):
                            spot = (x, y, rot)
                            break
                    if spot:
                        break
                if spot:
                    break
            if spot is None:
                failed.append(ref)
                order.remove(ref)
                continue
            add(ref, spot[0], spot[1], spot[2], side)
            order.remove(ref)
            progress = True
        if not progress:
            break
    return placed, order + failed
