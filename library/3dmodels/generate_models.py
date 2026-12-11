"""Generate simplified, dimensioned STEP models for parts whose KiCad footprint
references a 3D model that the KiCad library does not ship.

Each model is a set of coloured planar prisms (boxes, cylinders approximated by
24-sided prisms) written as an AP214 STEP file with an ADVANCED_BREP. Model
coordinates follow KiCad's convention: millimetres, origin at the footprint
origin, X right, Y = -footprint Y (model Y points "up" on the screen), Z up from
the board surface.

Dimensions come from the footprint's fabrication outline and pads plus the
manufacturer's outline drawing. They are envelope models for collision checks,
enclosure design and renders, not manufacturer CAD.

Run:  python generate_models.py   (writes masterclass.3dshapes/*.step)
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "masterclass.3dshapes"

BLACK = (0.12, 0.12, 0.13)
METAL = (0.78, 0.78, 0.80)
TIN = (0.88, 0.88, 0.86)
WHITE = (0.93, 0.92, 0.86)
GREEN = (0.08, 0.35, 0.15)
BEIGE = (0.82, 0.74, 0.56)
DARK = (0.05, 0.05, 0.05)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(a):
    n = math.sqrt(dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def newell(points):
    nx = ny = nz = 0.0
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    return unit((nx, ny, nz))


class Prism:
    """A convex planar polygon `base` (3D points) swept along vector `d`."""

    def __init__(self, base, d, colour):
        if dot(newell(base), d) < 0:
            base = list(reversed(base))
        self.base = base
        self.d = d
        self.colour = colour


def box(x0, x1, y0, y1, z0, z1, colour):
    base = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    return Prism(base, (0, 0, z1 - z0), colour)


def cylinder_z(cx, cy, r, z0, z1, colour, n=24):
    base = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z0) for i in range(n)]
    return Prism(base, (0, 0, z1 - z0), colour)


def cylinder_x(cy, cz, r, x0, x1, colour, n=24):
    base = [(x0, cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return Prism(base, (x1 - x0, 0, 0), colour)


def stadium_y(cx, width, z0, height, y0, y1, colour, n=10):
    """Rounded-slot (USB-C shell) cross-section in the XZ plane swept along Y."""
    r = height / 2
    zc = z0 + r
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((cx + width / 2 - r + r * math.cos(a), y0, zc + r * math.sin(a)))
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((cx - width / 2 + r + r * math.cos(a), y0, zc + r * math.sin(a)))
    return Prism(pts, (0, y1 - y0, 0), colour)


class StepWriter:
    def __init__(self, name):
        self.name = name
        self.lines = []
        self.n = 0

    def e(self, text):
        self.n += 1
        self.lines.append(f"#{self.n}={text};")
        return f"#{self.n}"

    def pt(self, p):
        return self.e(f"CARTESIAN_POINT('',({p[0]:.6f},{p[1]:.6f},{p[2]:.6f}))")

    def direction(self, v):
        return self.e(f"DIRECTION('',({v[0]:.9f},{v[1]:.9f},{v[2]:.9f}))")

    def solid(self, prism):
        base = prism.base
        top = [add(p, prism.d) for p in base]
        verts = base + top
        n = len(base)
        vids = [self.e(f"VERTEX_POINT('',{self.pt(v)})") for v in verts]
        edges = {}

        def edge(i, j):
            key = (min(i, j), max(i, j))
            if key not in edges:
                a, b = verts[key[0]], verts[key[1]]
                v = sub(b, a)
                length = math.sqrt(dot(v, v))
                line = self.e(f"LINE('',{self.pt(a)},{self.e(f'VECTOR({chr(39)}{chr(39)},{self.direction(unit(v))},{length:.6f})')})")
                edges[key] = self.e(f"EDGE_CURVE('',{vids[key[0]]},{vids[key[1]]},{line},.T.)")
            return edges[key], ".T." if i < j else ".F."

        faces = [list(reversed(range(n))), [n + i for i in range(n)]]
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, j, n + j, n + i])
        face_ids = []
        for loop in faces:
            oriented = []
            for k, i in enumerate(loop):
                j = loop[(k + 1) % len(loop)]
                eid, sense = edge(i, j)
                oriented.append(self.e(f"ORIENTED_EDGE('',*,*,{eid},{sense})"))
            pts = [verts[i] for i in loop]
            normal = newell(pts)
            ref = unit(sub(pts[1], pts[0]))
            axis = self.e(f"AXIS2_PLACEMENT_3D('',{self.pt(pts[0])},{self.direction(normal)},{self.direction(ref)})")
            plane = self.e(f"PLANE('',{axis})")
            eloop = self.e(f"EDGE_LOOP('',({','.join(oriented)}))")
            bound = self.e(f"FACE_OUTER_BOUND('',{eloop},.T.)")
            face_ids.append(self.e(f"ADVANCED_FACE('',({bound}),{plane},.T.)"))
        shell = self.e(f"CLOSED_SHELL('',({','.join(face_ids)}))")
        return self.e(f"MANIFOLD_SOLID_BREP('',{shell})")

    def write(self, prisms, path):
        app = self.e("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
        self.e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
        pctx = self.e(f"PRODUCT_CONTEXT('',{app},'mechanical')")
        prod = self.e(f"PRODUCT('{self.name}','{self.name}','',({pctx}))")
        pdf = self.e(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
        pdc = self.e(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')")
        pd = self.e(f"PRODUCT_DEFINITION('design','',{pdf},{pdc})")
        pds = self.e(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
        length = self.e("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
        angle = self.e("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))")
        solid_angle = self.e("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
        unc = self.e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-06),{length},'distance_accuracy_value','confusion accuracy')")
        ctx = self.e(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc}))"
                     f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({length},{angle},{solid_angle}))REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY'))")
        origin = self.e(f"AXIS2_PLACEMENT_3D('',{self.pt((0, 0, 0))},{self.direction((0, 0, 1))},{self.direction((1, 0, 0))})")
        solids = [self.solid(p) for p in prisms]
        rep = self.e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{self.name}',({origin},{','.join(solids)}),{ctx})")
        self.e(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
        styled = []
        colours = {}
        for prism, sid in zip(prisms, solids):
            if prism.colour not in colours:
                r, g, b = prism.colour
                col = self.e(f"COLOUR_RGB('',{r:.3f},{g:.3f},{b:.3f})")
                fasc = self.e(f"FILL_AREA_STYLE_COLOUR('',{col})")
                fas = self.e(f"FILL_AREA_STYLE('',({fasc}))")
                ssfa = self.e(f"SURFACE_STYLE_FILL_AREA({fas})")
                sss = self.e(f"SURFACE_SIDE_STYLE('',({ssfa}))")
                ssu = self.e(f"SURFACE_STYLE_USAGE(.BOTH.,{sss})")
                colours[prism.colour] = self.e(f"PRESENTATION_STYLE_ASSIGNMENT(({ssu}))")
            styled.append(self.e(f"STYLED_ITEM('color',({colours[prism.colour]}),{sid})"))
        self.e(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styled)}),{ctx})")
        header = ["ISO-10303-21;", "HEADER;", f"FILE_DESCRIPTION(('{self.name} simplified envelope model'),'2;1');",
                  f"FILE_NAME('{path.name}','2026-12-10T00:00:00',('pcb-design-masterclass'),(''),'generate_models.py','','');",
                  "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"]
        path.write_text("\n".join(header + self.lines + ["ENDSEC;", "END-ISO-10303-21;"]) + "\n", encoding="ascii")


def fy(y):
    """Footprint Y (down) to model Y (up)."""
    return -y


def pad_tab(x, y_fp, w, l, colour=TIN, t=0.1):
    return box(x - w / 2, x + w / 2, fy(y_fp) - l / 2, fy(y_fp) + l / 2, 0, t, colour)


MODELS = {}


def model(name):
    def register(fn):
        MODELS[name] = fn
        return fn
    return register


@model("USB_C_Receptacle_HRO_TYPE-C-31-M-12")
def usb_c_hro():
    # HRO TYPE-C-31-M-12: shell 8.94 x 7.30 x 3.26 mm, mouth at footprint +Y edge
    parts = [stadium_y(0, 8.94, 0.0, 3.26, fy(3.65), fy(-3.65), METAL),
             stadium_y(0, 8.34, 0.3, 2.66, fy(3.66), fy(3.0), DARK),
             box(-3.3, 3.3, fy(3.67), fy(0.5), 1.33, 1.93, BLACK)]
    for x in (-3.25, -2.45, 2.45, 3.25):
        parts.append(box(x - 0.3, x + 0.3, fy(-3.65), fy(-4.5), 0, 0.15, TIN))
    for x in (-1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75):
        parts.append(box(x - 0.13, x + 0.13, fy(-3.65), fy(-4.5), 0, 0.15, TIN))
    for x, y, l in ((-4.32, -3.13, 1.6), (4.32, -3.13, 1.6), (-4.32, 1.05, 1.1), (4.32, 1.05, 1.1)):
        parts.append(box(x - 0.25, x + 0.25, fy(y) - l / 2, fy(y) + l / 2, -1.6, 0.0, METAL))
    return parts


@model("SW_SPDT_Shouhan_MSK12C02")
def msk12c02():
    parts = [box(-3.35, 3.35, fy(1.2), fy(-1.4), 0, 1.5, METAL),
             box(-0.5, 0.5, fy(2.85), fy(1.2), 0.25, 1.25, BLACK)]
    for x in (-2.25, 0.75, 2.25):
        parts.append(box(x - 0.2, x + 0.2, fy(-1.4), fy(-2.4), 0, 0.12, TIN))
    for x in (-3.675, 3.675):
        for y in (-1.1, 1.1):
            parts.append(pad_tab(x, y, 0.9, 0.5))
    return parts


@model("JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal")
def jst_ph_s2b_sm4():
    parts = [box(-3.95, 3.95, fy(4.4), fy(-3.2), 0, 4.8, WHITE),
             box(-2.4, 2.4, fy(4.41), fy(1.0), 0.8, 4.0, DARK)]
    for x in (-1.0, 1.0):
        parts.append(box(x - 0.32, x + 0.32, fy(-3.2), fy(-4.2), 0, 0.2, TIN))
    for x in (-3.35, 3.35):
        parts.append(box(x - 0.6, x + 0.6, fy(4.2), fy(1.6), 0, 0.25, TIN))
    return parts


@model("Crystal_SMD_2012-2Pin_2.0x1.2mm")
def crystal_2012():
    return [box(-1.0, 1.0, -0.6, 0.6, 0, 0.2, BEIGE), box(-0.9, 0.9, -0.5, 0.5, 0.2, 0.5, METAL),
            pad_tab(-0.7, 0, 0.5, 1.0, TIN, 0.05), pad_tab(0.7, 0, 0.5, 1.0, TIN, 0.05)]


@model("Potentiometer_Alps_RK09L_Double_Vertical")
def rk09l_double():
    # dual-gang RK09L, body stands on the board, shaft parallel to the board along +X
    cy, cz = fy(2.5), 6.5
    parts = [box(3.5, 12.6, fy(8.55), fy(-3.55), 0, 12.0, BLACK),
             cylinder_x(cy, cz, 3.5, 12.6, 17.6, METAL),
             cylinder_x(cy, cz, 3.0, 17.6, 32.6, METAL)]
    for x in (0.0, 2.5):
        for y in (0.0, 2.5, 5.0):
            parts.append(box(x - 0.25, x + 0.25, fy(y) - 0.4, fy(y) + 0.4, -3.0, 0.5, TIN))
    for y in (-2.25, 7.25):
        parts.append(box(9.5, 10.5, fy(y) - 0.25, fy(y) + 0.25, -3.0, 0.5, METAL))
    return parts


@model("ublox_MAX")
def ublox_max():
    # u-blox MAX-M10S / MAX-8: 9.7 x 10.1 x 2.5 mm, LCC module with shield can
    parts = [box(-4.85, 4.85, -5.05, 5.05, 0, 0.8, GREEN), box(-4.6, 4.6, -4.8, 4.8, 0.8, 2.5, METAL)]
    for y in (-4.4, -3.3, -2.2, -1.1, 0.0, 1.1, 2.2, 3.3, 4.4):
        parts.append(box(-4.9, -4.3, fy(y) - 0.3, fy(y) + 0.3, 0, 0.82, (0.85, 0.7, 0.3)))
        parts.append(box(4.3, 4.9, fy(y) - 0.3, fy(y) + 0.3, 0, 0.82, (0.85, 0.7, 0.3)))
    return parts


@model("RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm")
def ec11e():
    cx, cy = 7.5, fy(2.5)
    parts = [box(1.5, 13.5, fy(8.3), fy(-3.3), 0, 6.5, METAL), box(2.0, 13.0, fy(7.8), fy(-2.8), 0, 5.0, BLACK),
             cylinder_z(cx, cy, 3.5, 6.5, 13.0, METAL), cylinder_z(cx, cy, 3.0, 13.0, 20.0, METAL)]
    for x, y in ((0, 0), (0, 2.5), (0, 5), (14.5, 0), (14.5, 5)):
        parts.append(box(x - 0.4, x + 0.4, fy(y) - 0.15, fy(y) + 0.15, -3.5, 0.5, TIN))
    for y in (-3.1, 8.1):
        parts.append(box(6.3, 8.7, fy(y) - 0.25, fy(y) + 0.25, -3.5, 0.5, METAL))
    return parts


@model("Texas_VQFN-RNR0011A-11")
def ti_rnr():
    # TPS61089 VQFN-HR (RNR) 2.0 x 2.5 x 1.0 mm envelope from the footprint fab outline
    parts = [box(-1.3, 1.3, -1.05, 1.05, 0.02, 1.0, BLACK)]
    for y in (-0.75, -0.25, 0.25, 0.75):
        parts.append(pad_tab(-1.15, y, 0.4, 0.22, TIN, 0.03))
        parts.append(pad_tab(1.15, y, 0.4, 0.22, TIN, 0.03))
    return parts


def cylinder_y(cx, cz, r, y0, y1, colour, n=24):
    base = [(cx + r * math.cos(2 * math.pi * i / n), y0, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return Prism(base, (0, y1 - y0, 0), colour)


@model("L_Taiyo-Yuden_NR-30xx")
def taiyo_nr30():
    # NR3015 / NR3012 shielded power inductor, 3.0 x 3.0 x 1.5 mm
    return [box(-1.5, 1.5, -1.5, 1.5, 0, 1.5, (0.2, 0.2, 0.22)), pad_tab(-1.05, 0, 0.8, 2.7, TIN, 0.05), pad_tab(1.05, 0, 0.8, 2.7, TIN, 0.05)]


@model("BNC_TEConnectivity_1478035_Horizontal")
def bnc_te_1478035():
    # right-angle PCB BNC: 11 x 11 mm body on the board, barrel along footprint -Y (off the board edge)
    axis_z = 6.0
    parts = [box(-5.5, 5.5, fy(5.5), fy(-5.5), 0, 11.0, METAL),
             cylinder_y(0, axis_z, 4.8, fy(-5.5), fy(-12.0), METAL),
             cylinder_y(0, axis_z, 4.2, fy(-12.0), fy(-16.9), METAL),
             cylinder_y(0, axis_z, 2.0, fy(-12.0), fy(-16.95), WHITE)]
    for x, y in ((0, 0), (-5.025, -5.025), (-5.025, 5.025), (5.025, -5.025), (5.025, 5.025)):
        parts.append(box(x - 0.5, x + 0.5, fy(y) - 0.5, fy(y) + 0.5, -3.0, 0.5, TIN))
    return parts


@model("WSON-12-1EP_3x2mm_P0.5mm_EP1x2.65")
def wson12_3x2():
    parts = [box(-1.0, 1.0, -1.5, 1.5, 0.02, 0.8, BLACK)]
    for i in range(6):
        y = -1.25 + 0.5 * i
        parts.append(pad_tab(-0.95, y, 0.3, 0.22, TIN, 0.03))
        parts.append(pad_tab(0.95, y, 0.3, 0.22, TIN, 0.03))
    return parts


@model("Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm")
def abracon_ase():
    return [box(-1.6, 1.6, -1.25, 1.25, 0, 0.3, BEIGE), box(-1.55, 1.55, -1.2, 1.2, 0.3, 1.0, METAL)]


@model("Lattice_caBGA-381_17x17mm_Layout20x20_P0.8mm")
def lattice_cabga381():
    # 17 x 17 mm caBGA, 1.4 mm max mounted height (0.3 mm balls + substrate + mould)
    parts = [box(-8.5, 8.5, -8.5, 8.5, 0.25, 0.6, GREEN), box(-8.4, 8.4, -8.4, 8.4, 0.6, 1.4, BLACK)]
    for i in range(20):
        for j in range(20):
            if (i, j) in ((0, 0),):
                continue
            x = -7.6 + 0.8 * j
            y = 7.6 - 0.8 * i
            parts.append(cylinder_z(x, y, 0.2, 0.0, 0.25, TIN, n=8))
    return parts


@model("MagneticBuzzer_CUI_CMT-8504-100-SMT")
def cmt8504():
    # CUI / Same Sky CMT-8504-100-SMT: 8.5 x 8.5 x 4.0 mm, sound port on top
    parts = [box(-4.25, 4.25, -4.25, 4.25, 0.0, 4.0, BLACK), cylinder_z(0, 0, 1.0, 4.0, 4.05, DARK)]
    for x, y in ((-3.5, -3.5), (3.5, -3.5), (-3.5, 3.5), (3.5, 3.5)):
        parts.append(pad_tab(x, y, 1.6, 1.6, TIN, 0.05))
    return parts


@model("LFBGA-289_14x14mm_Layout17x17_P0.8mm")
def lfbga289():
    # ST LFBGA289 14 x 14 mm, 0.8 mm pitch, 1.4 mm max mounted height
    parts = [box(-7.0, 7.0, -7.0, 7.0, 0.25, 0.6, GREEN), box(-6.9, 6.9, -6.9, 6.9, 0.6, 1.4, BLACK)]
    for i in range(17):
        for j in range(17):
            parts.append(cylinder_z(-6.4 + 0.8 * j, 6.4 - 0.8 * i, 0.2, 0.0, 0.25, TIN, n=8))
    return parts


@model("Micron_FBGA-96_8x14mm_Layout9x16_P0.8mm")
def micron_fbga96_8x14():
    # Micron DDR3L x16 FBGA-96 (TW), 8 x 14 mm, 1.2 mm max
    parts = [box(-4.0, 4.0, -7.0, 7.0, 0.25, 0.5, GREEN), box(-3.95, 3.95, -6.95, 6.95, 0.5, 1.2, BLACK)]
    for i in range(16):
        for c in (0, 1, 2, 6, 7, 8):
            parts.append(cylinder_z(-3.2 + 0.8 * c, 6.0 - 0.8 * i, 0.22, 0.0, 0.25, TIN, n=8))
    return parts


@model("RJ45_Hanrun_HR911105A_Horizontal")
def hr911105a():
    # HanRun HR911105A RJ45 with magnetics and LEDs: 16 x 21.3 x 13.5 mm, opening at footprint +Y
    parts = [box(-3.6, 12.5, fy(17.76), fy(-3.4), 0.0, 13.5, METAL),
             box(-0.9, 9.8, fy(17.8), fy(10.0), 2.0, 11.0, DARK),
             box(-3.0, -1.0, fy(17.8), fy(16.6), 9.5, 11.5, (0.9, 0.75, 0.1)),
             box(10.0, 12.0, fy(17.8), fy(16.6), 9.5, 11.5, (0.1, 0.7, 0.2))]
    for x, y in ((0, 0), (1.26, -2.54), (2.54, 0), (3.81, -2.54), (5.08, 0), (6.35, -2.54), (7.62, 0), (8.88, -2.54)):
        parts.append(cylinder_z(x, fy(y), 0.3, -3.0, 0.0, TIN, n=8))
    return parts


@model("microSD_HC_Molex_104031-0811")
def molex_104031():
    # Molex 104031-0811 push-push microSD socket: metal shell ~11.7 x 12.1 x 1.42 mm
    parts = [box(-5.85, 5.85, fy(6.5), fy(-5.6), 0.0, 1.42, METAL), box(-5.0, 5.0, fy(6.55), fy(5.8), 0.3, 1.1, DARK)]
    for x in (-3.1, -2.0, -0.9, 0.2, 1.29, 2.39, 3.49, 4.54):
        parts.append(box(x - 0.3, x + 0.3, fy(-5.0), fy(-5.9), 0.0, 0.1, TIN))
    return parts


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in MODELS.items():
        StepWriter(name).write(fn(), OUT / f"{name}.step")
        print("wrote", OUT / f"{name}.step")
