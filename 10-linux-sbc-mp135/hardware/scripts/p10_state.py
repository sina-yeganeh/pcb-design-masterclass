# P10 session state restore (exec after pcbkit.py, negotiate.py, helpers_p8.py)
P10 = REPO / "10-linux-sbc-mp135"
HW = P10 / "hardware"
NAME = "linux-sbc-mp135"
SCH = HW / f"{NAME}.kicad_sch"
PRO = HW / f"{NAME}.kicad_pro"
BOARD10 = HW / f"{NAME}.kicad_pcb"
fan10 = {k: tuple(v) for k, v in json.loads((SCRATCH / "p10" / "fan10.json").read_text(encoding="utf-8")).items()}
board = kicad.BoardFile.load(BOARD10)
PADS = {p["pad"]: p for p in board.pads()}
ddr_nets = [n for n in board.nets() if n.startswith("/DDR_") and "ZQ" not in n and len(board.pads(n)) >= 2]
L4 = ("F.Cu", "In2.Cu", "In3.Cu", "B.Cu")
PWRNETS10 = {"GND", "+3V3", "+1V25", "+1V35", "+1V35_CPU", "+3V3A", "/+3V3_USBHS", "/VDDA1V8_REG", "/VDDA1V1_REG", "/VREF_DDR"}


def near(x1, y1, x2, y2, layer=None):
    out = set()
    for c in board.copper(layer) if layer else board.copper():
        if c["kind"] == "pad":
            continue
        b_ = c["boxMm"]
        if b_[0] < x2 and b_[2] > x1 and b_[1] < y2 and b_[3] > y1:
            out.add(c["net"])
    return out


def make_neg10(nets, box, layers, grid=0.1, rt=0.2, rv=0.4, via_cost=3.0, lc=None, in3_box=(132.8, 112.0, 162.0, 145.0), fan=None):
    fan = fan10 if fan is None else fan
    install_rules_override(board)
    x1, y1, x2, y2 = in3_box
    outside = [[(box[0] - 1, box[1] - 1), (x1, box[1] - 1), (x1, box[3] + 1), (box[0] - 1, box[3] + 1)],
               [(x2, box[1] - 1), (box[2] + 1, box[1] - 1), (box[2] + 1, box[3] + 1), (x2, box[3] + 1)]]
    ng_ = Negotiator(board, nets, grid=grid, layers=layers, via_cost=via_cost,
                     layer_cost=lc or {"F.Cu": 1.0, "In2.Cu": 1.0, "In3.Cu": 1.1, "B.Cu": 1.2}, bounds=box,
                     forbid={"In3.Cu": outside} if "In3.Cu" in layers else None)
    for n in nets:
        for p in board.pads(n):
            if p["pad"] in fan:
                x, y = fan[p["pad"]]
                ng_.pad_override[p["pad"]] = {"at": [x, y], "sizeMm": [0.45, 0.45], "boxMm": [x - 0.225, y - 0.225, x + 0.225, y + 0.225],
                                              "throughHole": True, "layers": list(layers)}
    ng_.ignore_near_fine_pads(radius=0.25, max_pad=0.4)
    ng_.prepare(no_via_near_fine=0.0)
    for net in ng_.nets:
        ok, vok, w = ng_.static[net]
        for li, l in enumerate(ng_.layers):
            ok[li] &= np.asarray(board.room(ng_.X, ng_.Y, l, net)) >= w / 2 + 0.02
        ng_.static[net] = (ok, vok, w)
    ng_.r_track, ng_.r_via = rt, rv
    return ng_


def fan_sets():
    spots, segs = set(), set()
    for pad, s_ in fan10.items():
        if pad in PADS:
            spots.add((round(s_[0], 3), round(s_[1], 3)))
            segs.add(((round(PADS[pad]["at"][0], 3), round(PADS[pad]["at"][1], 3)), (round(s_[0], 3), round(s_[1], 3))))
    return spots, segs


def rip_keep_fan(nets):
    spots, segs = fan_sets()
    ids = []
    for c in board.copper():
        if c["net"] not in nets or c["kind"] == "pad":
            continue
        if c["kind"] == "via":
            if (round(c["at"][0], 3), round(c["at"][1], 3)) in spots:
                continue
            ids.append(c["id"])
        elif c["kind"] == "segment":
            a = (round(c["start"][0], 3), round(c["start"][1], 3))
            b_ = (round(c["end"][0], 3), round(c["end"][1], 3))
            if (a, b_) in segs or (b_, a) in segs:
                continue
            ids.append(c["id"])
    board.take_up(ids)
    return len(ids)


def open_of(nets):
    return [n for n in nets if board.connections([n])[n]["missing"]]


def route_round(nets, layers=L4, grid=0.1, rt=0.2, rv=0.4, iters=15, deadline=90, margin=0.03, box=(117.0, 112.0, 171.0, 145.0)):
    ng = make_neg10(nets, box, layers, grid=grid, rt=rt, rv=rv)
    for net in ng.nets:
        ok, vok, w = ng.static[net]
        for li, l in enumerate(ng.layers):
            ok[li] &= np.asarray(board.room(ng.X, ng.Y, l, net)) >= w / 2 + margin
        ng.static[net] = (ok, vok, w)
    r_ = ng.run_best(iters=iters, deadline=deadline, pres0=0.5)
    bn = dict(ng.bad_nets)
    fz = lay_dedupe(ng, [n for n in nets if n not in bn and ng.paths.get(n)] + list(bn))
    return r_["log"][-1] if r_["log"] else None, [f[0] if isinstance(f, tuple) else f for f in fz], [n for n in nets if ng.paths.get(n) is None]
