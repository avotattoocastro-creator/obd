"""Custom symbols for the obd project library (KiCad 7 sym-lib format)."""

def _pin(ptype, x, y, ang, name, num, length=2.54, hide=False):
    h = ' hide' if hide else ''
    return (f'(pin {ptype} line (at {x} {y} {ang}) (length {length}){h}\n'
            f'  (name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'  (number "{num}" (effects (font (size 1.27 1.27))))\n)')


def _sym(name, ref, value, fp, ds, desc, rect, pins, ref_at, val_at):
    x0, y0, x1, y1 = rect
    body = '\n'.join(pins)
    return f'''(symbol "{name}" (in_bom yes) (on_board yes)
  (property "Reference" "{ref}" (at {ref_at[0]} {ref_at[1]} 0) (effects (font (size 1.27 1.27))))
  (property "Value" "{value}" (at {val_at[0]} {val_at[1]} 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (property "Datasheet" "{ds}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (property "ki_description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (symbol "{name}_0_1"
    (rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.254) (type default)) (fill (type background)))
  )
  (symbol "{name}_1_1"
{body}
  )
)'''


def j1962():
    names = {1: 'OEM1/SWCAN', 2: 'J1850+', 3: 'CAN2_H', 4: 'CHASSIS_GND', 5: 'SIGNAL_GND',
             6: 'CAN_H', 7: 'K_LINE', 8: 'OEM8/DOIP_ACT', 9: 'OEM9', 10: 'J1850-',
             11: 'CAN2_L', 12: 'OEM12/DOIP_RX+', 13: 'OEM13/DOIP_RX-', 14: 'CAN_L',
             15: 'L_LINE', 16: 'VBAT'}
    pins = []
    for i in range(1, 17):
        y = 19.05 - (i - 1) * 2.54
        pins.append(_pin('passive', 10.16, y, 180, names[i], i))
    return _sym('J1962_Male', 'J', 'J1962_Male', 'obd:J1962_Male_PCB', '~',
                'Conector OBD-II SAE J1962 macho, 16 pines',
                (-7.62, 21.59, 7.62, -21.59), pins, (0, 22.86), (0, -22.86))


def l9637d():
    p = [
        _pin('output', -10.16, 2.54, 0, 'RX', 1),
        _pin('output', -10.16, -2.54, 0, 'LO', 2),
        _pin('power_in', 0, 10.16, 270, 'VCC', 3),
        _pin('input', -10.16, 0, 0, 'TX', 4),
        _pin('power_in', 0, -10.16, 90, 'GND', 5),
        _pin('bidirectional', 10.16, 2.54, 180, 'K', 6),
        _pin('power_in', 2.54, 10.16, 270, 'VS', 7),
        _pin('input', 10.16, -2.54, 180, 'LI', 8),
    ]
    return _sym('L9637D', 'U', 'L9637D', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
                'https://www.st.com/resource/en/datasheet/l9637.pdf',
                'Transceptor ISO 9141 K-line con comparador L',
                (-7.62, 7.62, 7.62, -7.62), p, (0, 11.43), (0, -11.43))


def esp32c6_mini():
    p = []
    # power
    p.append(_pin('power_in', 0, 25.4, 270, '3V3', 3))
    gnd = [1, 2, 11, 14] + list(range(36, 54))
    for i, n in enumerate(gnd):
        p.append(_pin('power_in', 0, -25.4, 90, 'GND', n, hide=(i > 0)))
    # left side: EN + strapping/boot + UART0
    left = [('input', 'EN', 8), ('bidirectional', 'IO9', 23), ('bidirectional', 'IO8', 22),
            ('bidirectional', 'RXD0', 30), ('bidirectional', 'TXD0', 31),
            ('bidirectional', 'IO12', 17), ('bidirectional', 'IO13', 18),
            ('bidirectional', 'IO4', 9), ('bidirectional', 'IO5', 10), ('bidirectional', 'IO15', 20)]
    y = 20.32
    for t, nm, num in left:
        p.append(_pin(t, -15.24, y, 0, nm, num)); y -= 2.54
    right = [('bidirectional', f'IO{n}', num) for n, num in
             [(0, 12), (1, 13), (2, 5), (3, 6), (6, 15), (7, 16), (14, 19), (18, 24), (19, 25),
              (20, 26), (21, 27), (22, 28), (23, 29)]]
    y = 20.32
    for t, nm, num in right:
        p.append(_pin(t, 15.24, y, 180, nm, num)); y -= 2.54
    for i, num in enumerate([4, 7, 21, 32, 33, 34, 35]):
        p.append(_pin('no_connect', 15.24, -15.24 - i * 0.0, 180, 'NC', num, hide=True))
    return _sym('ESP32-C6-MINI-1', 'U', 'ESP32-C6-MINI-1', 'RF_Module:ESP32-C6-MINI-1',
                'https://documentation.espressif.com/esp32-c6-mini-1_mini-1u_datasheet_en.pdf',
                'Modulo Wi-Fi 6 + BLE 5 ESP32-C6, antena PCB',
                (-12.7, 22.86, 12.7, -22.86), p, (0, 27.94), (0, -27.94))


ALL = {'J1962_Male': j1962, 'L9637D': l9637d, 'ESP32-C6-MINI-1': esp32c6_mini}


def lib_file():
    return '(kicad_symbol_lib (version 20220914) (generator obd_gen)\n' + \
        '\n'.join(f() for f in ALL.values()) + '\n)\n'
