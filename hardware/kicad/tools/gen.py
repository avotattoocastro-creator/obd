import sys, uuid, os, re
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, find, unq
import design, customlib

OUT = sys.argv[1]
PROJ = 'obd'
SYMDIR = '/usr/share/kicad/symbols'
NS = uuid.UUID('6f1c2a3e-0b7d-4c55-9a8e-1d2b3c4d5e6f')


def U(*k):
    return str(uuid.uuid5(NS, '/'.join(map(str, k))))


ROOT = U('root')

# ------------------------------------------------------------------ libraries
_libcache = {}


def lib_syms(lib):
    if lib not in _libcache:
        if lib == 'obd':
            txt = customlib.lib_file()
        else:
            txt = open(f'{SYMDIR}/{lib}.kicad_sym').read()
        L = parse(txt)[0]
        _libcache[lib] = {unq(s[1]): s for s in find(L, 'symbol')}
    return _libcache[lib]


def ser(x):
    if isinstance(x, list):
        return '(' + ' '.join(ser(e) for e in x) + ')'
    return x


def flat_symbol(lib_id):
    lib, name = lib_id.split(':')
    syms = lib_syms(lib)
    s = syms[name]
    ext = find(s, 'extends')
    if ext:
        parent = syms[unq(ext[0][1])]
        pname = unq(parent[1])
        props = find(s, 'property')
        body = []
        for e in parent[2:]:
            if isinstance(e, list) and e[0] == 'property':
                continue
            if isinstance(e, list) and e[0] == 'symbol':
                e = [e[0], '"' + unq(e[1]).replace(pname, name, 1) + '"'] + e[2:]
            body.append(e)
        # keep header flags of parent (pin_names etc) before properties
        head = [e for e in body if not (isinstance(e, list) and e[0] == 'symbol')]
        subs = [e for e in body if isinstance(e, list) and e[0] == 'symbol']
        s = ['symbol', f'"{name}"'] + head + props + subs
    s = list(s)
    s[1] = f'"{lib_id}"'
    return s


def sym_pins(flat):
    pins = []
    for sub in find(flat, 'symbol'):
        unit = int(unq(sub[1]).rsplit('_', 2)[-2])
        for p in find(sub, 'pin'):
            num = unq(find(p, 'number')[0][1])
            at = find(p, 'at')[0]
            x, y, a = float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0
            pins.append(dict(num=num, type=p[1], x=x, y=y, a=a, unit=unit))
    return pins


def prop(flat, key):
    for p in find(flat, 'property'):
        if unq(p[1]) == key:
            return unq(p[2])
    return ''


# ------------------------------------------------------------------ helpers
def g(v):  # snap to 1.27 grid
    return round(round(v / 1.27) * 1.27, 4)


AWAY = {0: 'L', 180: 'R', 90: 'D', 270: 'U'}  # pin angle -> direction away from body
LABEL_ANG = {'L': 180, 'R': 0, 'U': 90, 'D': 270}
PWR_ROT = {  # power symbol rotation so graphic points away
    'GND': {'D': 0, 'U': 180, 'L': 270, 'R': 90},
    'UP': {'U': 0, 'D': 180, 'L': 90, 'R': 270},
}
FONT = '(effects (font (size 1.27 1.27)))'
FONT_H = '(effects (font (size 1.27 1.27)) hide)'


class Sheet:
    def __init__(self, name, title, page):
        self.name, self.title, self.page = name, title, page
        self.uuid = U('sheet', name)
        self.items = []
        self.used_libs = {}
        self.pwr = 0

    def path(self):
        return f'/{ROOT}/{self.uuid}'


sheets = {n: Sheet(n, t, i + 2) for i, (n, t) in enumerate(design.SHEETS)}
pwr_counter = [0]


def place_symbol(sh, lib_id, ref, value, fp, x, y, pins_nets, extra_props=None, unit=1, rdy=-2.54, vdy=2.54):
    flat = flat_symbol(lib_id)
    sh.used_libs[lib_id] = flat
    if fp is None:
        fp = prop(flat, 'Footprint')
    ds = prop(flat, 'Datasheet') or '~'
    uid = U(sh.name, ref, 'sym')
    is_pwr = ref.startswith('#')
    props = [
        f'(property "Reference" "{ref}" (at {x} {g(y + rdy)} 0) {FONT_H if is_pwr else FONT})',
        f'(property "Value" "{value}" (at {x} {g(y + vdy)} 0) {FONT_H if ref.startswith("#FLG") else FONT})',
        f'(property "Footprint" "{fp}" (at {x} {y} 0) {FONT_H})',
        f'(property "Datasheet" "{ds}" (at {x} {y} 0) {FONT_H})',
    ]
    for k, v in (extra_props or {}).items():
        props.append(f'(property "{k}" "{v}" (at {x} {y} 0) {FONT_H})')
    pins = sym_pins(flat)
    pin_uuids = ' '.join(f'(pin "{p["num"]}" (uuid {U(uid, p["num"], i)}))' for i, p in enumerate(pins))
    inbom = 'no' if is_pwr else 'yes'
    sh.items.append(
        f'(symbol (lib_id "{lib_id}") (at {x} {y} 0) (unit {unit}) (in_bom {inbom}) (on_board {inbom}) (dnp no)\n'
        f'  (uuid {uid})\n  ' + '\n  '.join(props) + f'\n  {pin_uuids}\n'
        f'  (instances (project "{PROJ}" (path "{sh.path()}" (reference "{ref}") (unit {unit}))))\n)')
    return pins


def endpoint(x, y, p):
    return g(x + p['x']), g(y - p['y'])


def attach(sh, ex, ey, d, net, key):
    if net == 'NC':
        sh.items.append(f'(no_connect (at {ex} {ey}) (uuid {U(sh.name, key, "nc")}))')
        return
    if net in design.POWER:
        pwr_counter[0] += 1
        ref = f'#PWR{pwr_counter[0]:03d}'
        kind = 'GND' if net == 'GND' else 'UP'
        rot = PWR_ROT[kind][d]
        lib_id = f'power:{net}'
        flat = flat_symbol(lib_id)
        sh.used_libs[lib_id] = flat
        uid = U(sh.name, key, 'pwr')
        sh.items.append(
            f'(symbol (lib_id "{lib_id}") (at {ex} {ey} {rot}) (unit 1) (in_bom yes) (on_board yes) (dnp no)\n'
            f'  (uuid {uid})\n'
            f'  (property "Reference" "{ref}" (at {ex} {ey} 0) {FONT_H})\n'
            f'  (property "Value" "{net}" (at {ex} {ey} 0) {FONT})\n'
            f'  (property "Footprint" "" (at {ex} {ey} 0) {FONT_H})\n'
            f'  (property "Datasheet" "" (at {ex} {ey} 0) {FONT_H})\n'
            f'  (pin "1" (uuid {U(uid, "p")}))\n'
            f'  (instances (project "{PROJ}" (path "{sh.path()}" (reference "{ref}") (unit 1))))\n)')
        return
    ang = LABEL_ANG[d]
    just = 'right' if ang in (180, 270) else 'left'
    sh.items.append(
        f'(global_label "{net}" (shape passive) (at {ex} {ey} {ang}) (fields_autoplaced)\n'
        f'  (effects (font (size 1.27 1.27)) (justify {just}))\n  (uuid {U(sh.name, key, "gl")})\n'
        f'  (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {ex} {ey} 0) {FONT_H})\n)')


# ------------------------------------------------------------------ layout
PAPER = {'mcu': ('A3', 420, 297)}


def body_bbox(flat):
    xs, ys = [], []
    for sub in find(flat, 'symbol'):
        for r in find(sub, 'rectangle'):
            for k in ('start', 'end'):
                e = find(r, k)[0]; xs.append(float(e[1])); ys.append(float(e[2]))
        for c in find(sub, 'circle'):
            e = find(c, 'center')[0]; rad = float(find(c, 'radius')[0][1])
            xs += [float(e[1]) - rad, float(e[1]) + rad]; ys += [float(e[2]) - rad, float(e[2]) + rad]
        for p in find(sub, 'pin'):
            at = find(p, 'at')[0]; xs.append(float(at[1])); ys.append(float(at[2]))
    return min(xs), max(xs), min(ys), max(ys)


def extent(part):
    flat = flat_symbol(part['lib'])
    pins = sym_pins(flat)
    x0, x1, y0, y1 = body_bbox(flat)
    L = R = Ub = Db = 0
    for p in pins:
        net = part['pins'].get(p['num'], '')
        ln = 3 if net in design.POWER or net == 'NC' else 2.5 + 1.3 * len(net)
        d = AWAY[p['a']]
        if d == 'L': L = max(L, ln)
        if d == 'R': R = max(R, ln)
        if d == 'U': Ub = max(Ub, ln)
        if d == 'D': Db = max(Db, ln)
    txt = max(len(part['value']), len(part['ref'])) * 1.3
    w = max((x1 - x0) + L + R, txt) + 6
    top = y1 + Ub + 2.5
    bot = -(y0 - Db - 2.5)
    h = top + bot + 4
    left = min(x0 - L, -txt / 2)
    part['_ref_dy'] = -top
    part['_val_dy'] = bot
    return w, h, left, top


for sh in sheets.values():
    paper = PAPER.get(sh.name, ('A4', 297, 210))
    sh.paper = paper[0]
    W = paper[1] - 20
    cx, cy, rowh = 15.0, 25.0, 0
    parts = [p for p in design.parts if p['sheet'] == sh.name]
    # big parts first
    parts.sort(key=lambda p: -len(p['pins']))
    for part in parts:
        w, h, offx, offy = extent(part)
        if cx + w > W:
            cx = 15.0
            cy += rowh + 4
            rowh = 0
        x = g(cx - offx)
        y = g(cy + offy)
        missing = []
        flat = flat_symbol(part['lib'])
        props = {'MPN': part['mpn']} if part['mpn'] else None
        pins = place_symbol(sh, part['lib'], part['ref'], part['value'], part['fp'], x, y, part['pins'], props, rdy=part['_ref_dy'], vdy=part['_val_dy'])
        seen = set()
        for p in pins:
            net = part['pins'].get(p['num'])
            if net is None:
                if p['type'] == 'no_connect':
                    continue
                missing.append(p['num'])
                continue
            ex, ey = endpoint(x, y, p)
            if (ex, ey) in seen:
                continue  # stacked pins share one label
            seen.add((ex, ey))
            attach(sh, ex, ey, AWAY[p['a']], net, f'{part["ref"]}.{p["num"]}')
        if missing:
            raise SystemExit(f'{part["ref"]} pins without net: {missing}')
        cx += w + 4
        rowh = max(rowh, h)
    if cy + rowh > paper[2] - 10:
        print(f'WARNING sheet {sh.name} overflows height ({cy + rowh:.0f} mm)')


# ------------------------------------------------------------------ write
def write_sheet(sh):
    libs = '\n'.join(ser(f) for f in sh.used_libs.values())
    txt = (f'(kicad_sch (version 20230121) (generator eeschema)\n'
           f'(uuid {sh.uuid})\n(paper "{sh.paper}")\n'
           f'(title_block (title "{sh.title}") (company "AVO") (rev "v1-borrador"))\n'
           f'(lib_symbols\n{libs}\n)\n' + '\n'.join(sh.items) + '\n)\n')
    open(f'{OUT}/{sh.name}.kicad_sch', 'w').write(txt)


for sh in sheets.values():
    write_sheet(sh)

blocks = []
for i, sh in enumerate(sheets.values()):
    x, y = 30 + (i % 2) * 110, 40 + (i // 2) * 60
    blocks.append(
        f'(sheet (at {x} {y}) (size 80 40) (fields_autoplaced)\n'
        f'  (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))\n'
        f'  (uuid {sh.uuid})\n'
        f'  (property "Sheetname" "{sh.title}" (at {x} {y - 0.7} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
        f'  (property "Sheetfile" "{sh.name}.kicad_sch" (at {x} {y + 40.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
        f'  (instances (project "{PROJ}" (path "/{ROOT}" (page "{sh.page}"))))\n)')
root = (f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {ROOT})\n(paper "A4")\n'
        f'(title_block (title "Nodo OBD v1") (company "AVO") (rev "v1-borrador"))\n(lib_symbols)\n'
        + '\n'.join(blocks) +
        '\n(sheet_instances (path "/" (page "1")))\n)\n')
open(f'{OUT}/{PROJ}.kicad_sch', 'w').write(root)
open(f'{OUT}/{PROJ}.kicad_sym', 'w').write(customlib.lib_file())
open(f'{OUT}/sym-lib-table', 'w').write(
    '(sym_lib_table\n  (version 7)\n  (lib (name "obd")(type "KiCad")(uri "${KIPRJMOD}/obd.kicad_sym")(options "")(descr "Simbolos propios del nodo OBD"))\n)\n')
if not os.path.exists(f'{OUT}/{PROJ}.kicad_pro'):
    open(f'{OUT}/{PROJ}.kicad_pro', 'w').write('{\n  "meta": {"filename": "obd.kicad_pro", "version": 1}\n}\n')
print('ok', sum(len(s.items) for s in sheets.values()), 'items')
