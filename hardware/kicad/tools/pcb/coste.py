"""Coste del nodo v1 a partir de las existencias JLCPCB (out_stock/stock_jlc.json) y de las tarifas de JLCPCB.

Uso: python3 coste.py out_stock/stock_jlc.json salida.xlsx
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

USD_EUR = 1 / 1.0865   # BCE/Banque de France 07/12/2026: 1 EUR = 1,0865 USD
QTYS = [5, 100, 1000]

# ref, descripción, cant/placa, LCSC, juntas por pieza, nota
BOM = [
    ('U4', 'MCU STM32H563VGT6 (1 MB; sustituye a VIT6)', 1, 'C18221950', 100, 'CAMBIO: VIT6 sin stock y a 28 $; VGT6 mismo patillaje'),
    ('U10', 'Módulo ESP32-C6-MINI-1-N4', 1, 'C5736265', 53, ''),
    ('U2', 'Buck LMR36510ADDAR 65 V 1 A', 1, 'C1858393', 9, 'POCO STOCK (30 uds)'),
    ('U1', 'Diodo ideal LM74700QDBVRQ1', 1, 'C2941042', 6, 'Alternativa compatible MX74700T C22468156 (0,55 $)'),
    ('U3', 'LDO TLV75733PDBVR 3,3 V 1 A', 1, 'C485517', 5, ''),
    ('U5', 'Flash W25Q128JVSIQ 16 MB', 1, 'C97521', 8, ''),
    ('U6', 'Elemento seguro ATECC608B-MAHDA', 1, 'C1518773', 9, ''),
    ('U7,U8', 'Transceptor CAN FD TJA1462AT (SOIC-8)', 2, 'C3234095', 8, 'CAMBIO: TCAN1462 casi sin stock; VIO en pin 5 confirmado (hoja NXP)'),
    ('U9', 'K-line L9637D', 1, 'C153038', 8, ''),
    ('U11', 'ESD USB USBLC6-2SC6', 1, 'C2827654', 6, ''),
    ('D3,D4', 'ESD CAN NUP2105LT1G', 2, 'C2890118', 3, ''),
    ('D1', 'TVS SMCJ26CA', 1, 'C438209', 2, ''),
    ('Q1', 'MOSFET N 60 V TO-252 (IPD50N06S4L-12-VB)', 1, 'C7428997', 3, 'Original Infineon sin stock; equivalente VBsemi'),
    ('Q2', 'MOSFET P BSS84', 1, 'C8492', 3, ''),
    ('Q3,Q4', 'MOSFET N 2N7002', 2, 'C8545', 3, ''),
    ('D5', 'Diodo BAS16 SOD-323', 1, 'C131148', 2, ''),
    ('D6,D7', 'ESD 24 V SOD-323', 2, 'C7508753', 2, ''),
    ('D8', 'Schottky SS14', 1, 'C2480', 2, ''),
    ('F1', 'Fusible 1 A 1206', 1, 'C151135', 2, ''),
    ('FB1', 'Ferrita BLM15AG121', 1, 'C85812', 2, ''),
    ('L1', 'Bobina 22 uH SRN6045TA', 1, 'C2044314', 2, ''),
    ('J5', 'USB-C TYPE-C-31-M-12', 1, 'C165948', 20, ''),
    ('SW1', 'Pulsador TS-1088 (sustituye a TL3342)', 1, 'C720477', 4, 'CAMBIO: TL3342 cuesta 1 $'),
    ('Y1', 'Cristal 25 MHz 3225', 1, 'C9006', 4, ''),
    ('Y2', 'Cristal 32,768 kHz 3215', 1, 'C7275970', 2, 'CAMBIO de huella: 2012 -> 3215'),
    ('D2', 'LED RGB 1615 ánodo común', 1, 'C965840', 4, 'CAMBIO de huella: 1210 -> 1615; confirmar patillaje'),
    ('C 100nF', 'Cond. 100 nF 0402', 20, 'C1525', 2, ''),
    ('C2', 'Cond. 10 uF 50 V 1206', 1, 'C13585', 2, ''),
    ('C3,C37', 'Cond. 100 nF 50 V 0603', 2, 'C14663', 2, ''),
    ('C4,C5', 'Cond. 4,7 uF 50 V 1206', 2, 'C51205', 2, ''),
    ('C6,C10', 'Cond. 1 uF 0603', 2, 'C15849', 2, ''),
    ('C8,C9', 'Cond. 22 uF 0805', 2, 'C45783', 2, ''),
    ('C11,C38', 'Cond. 10 uF 0805', 2, 'C15850', 2, ''),
    ('C18', 'Cond. 4,7 uF 0603', 1, 'C19666', 2, ''),
    ('C20,C40', 'Cond. 1 uF 0402', 2, 'C52923', 2, ''),
    ('C22,C23', 'Cond. 2,2 uF 0603', 2, 'C23630', 2, ''),
    ('C25,C26', 'Cond. 10 pF 0402', 2, 'C1545', 2, ''),
    ('C27,C28', 'Cond. 6,8 pF 0402', 2, 'C1576', 2, ''),
    ('R 100k', 'Res. 100 k 1 % 0402', 7, 'C25741', 2, ''),
    ('R 10k', 'Res. 10 k 1 % 0402', 11, 'C25744', 2, ''),
    ('R2', 'Res. 20 k 0402', 1, 'C25765', 2, ''),
    ('R5', 'Res. 24,9 k 1 % 0402', 1, 'C25874', 2, ''),
    ('R10,R11', 'Res. 4,7 k 0402', 2, 'C25900', 2, ''),
    ('R12-R14', 'Res. 1 k 0402', 3, 'C11702', 2, ''),
    ('R27,R28', 'Res. 5,1 k 0402', 2, 'C25905', 2, ''),
    ('R21,R22', 'Res. 510 1 W 2512 (UniOhm 25121WF5100T4E)', 2, 'C620888', 2, 'CAMBIO: 2010 con 120 uds -> 2512 con 8160'),
]
OTHER = [  # fuera de JLCPCB: estimaciones, USD por unidad para 5 / 100 / 1000
    ('J1', 'Conector OBD-II J1962 macho para PCB (16 pines, soldado a mano)', [2.50, 1.20, 0.70], 'ESTIMACIÓN: no está en JLCPCB; proveedor por confirmar'),
]
# placa 4 capas ~55 x 35 mm, USD por unidad (ESTIMACIÓN, calculadora de JLCPCB no consultada)
PCB = {5: 2.0, 100: 0.45, 1000: 0.22}
CAJA = {5: 1.0, 100: 1.5, 1000: 1.8}   # 5: impresión PETG propia; 100: impresión; 1000: caja OBD estándar / molde amortizado
ENVIO = {5: 25.0, 100: 40.0, 1000: 150.0}  # envío DHL a España por pedido (ESTIMACIÓN)


def price(ladder, n):
    p = ladder[0][1]
    for start, pr in ladder:
        if n >= start:
            p = pr
    return p


def main():
    d = json.load(open(sys.argv[1]))
    idx = {}
    for v in d['search'].values():
        if isinstance(v, list):
            for i in v:
                idx.setdefault(i['lcsc'], i)
    rows, totals = [], {q: dict(parts=0.0, joints=0, ext=0, other=0.0) for q in QTYS}
    for ref, desc, n, code, joints, note in BOM:
        it = idx[code]
        r = dict(ref=ref, desc=desc, n=n, code=code, mpn=it['mpn'], stock=it['stock'],
                 lib='Basic' if it['library'] == 'base' else 'Extended', note=note, unit={})
        for q in QTYS:
            need = n * q
            pu = price(it['prices'], need)
            r['unit'][q] = pu * n
            totals[q]['parts'] += pu * n
            totals[q]['joints'] += joints * n
            if r['lib'] == 'Extended':
                totals[q]['ext'] += 1
            if (it['stock'] or 0) < need:
                r['note'] = (r['note'] + '; ' if r['note'] else '') + f'SIN STOCK SUFICIENTE para {q} uds'
        rows.append(r)
    res = {}
    for i, q in enumerate(QTYS):
        t = totals[q]
        econ = q < 1000
        setup = 8.18 if econ else 25.56
        stencil = 1.53 if econ else 8.21
        ext_fee = t['ext'] * (3.07 if econ else 1.53)
        smt = t['joints'] * 0.0016 * q
        manual = 16 * 0.0164 * q + 3.58  # J1962 a mano
        packing = 0 if econ else 0.5
        assembly = (setup + stencil + ext_fee + smt + manual) / q + packing
        other = sum(o[2][i] for o in OTHER)
        res[q] = dict(componentes=t['parts'], conector=other, pcb=PCB[q], montaje=assembly,
                      caja=CAJA[q], envio=ENVIO[q] / q)
        res[q]['total'] = sum(res[q].values())
    # ---- xlsx
    wb = Workbook()
    ws = wb.active; ws.title = 'Resumen'
    H = Font(bold=True); fill = PatternFill('solid', fgColor='DDEBF7')
    ws.append(['Coste por unidad del nodo v1 (USD salvo indicación)']); ws['A1'].font = Font(bold=True, size=13)
    ws.append([f'Precios y existencias JLCPCB/LCSC consultados desde GitHub Actions el {d["date_utc"]}. 1 EUR = 1,0865 USD (07/12/2026). Sin IVA ni aranceles.'])
    ws.append([])
    ws.append(['Concepto'] + [f'{q} uds' for q in QTYS])
    for c in ws[4]: c.font = H; c.fill = fill
    names = dict(componentes='Componentes SMD (JLCPCB)', conector='Conector OBD J1962 (estimación)',
                 pcb='PCB 4 capas (estimación)', montaje='Montaje JLCPCB (tarifa publicada)',
                 caja='Caja (estimación)', envio='Envío a España (estimación)', total='TOTAL USD por unidad')
    for k, label in names.items():
        ws.append([label] + [round(res[q][k], 2) for q in QTYS])
    ws.append(['TOTAL EUR por unidad'] + [round(res[q]['total'] * USD_EUR, 2) for q in QTYS])
    for c in ws[ws.max_row]: c.font = H
    for c in ws[ws.max_row - 1]: c.font = H
    ws.append([])
    ws.append(['Coste del pedido completo (EUR)'] + [round(res[q]['total'] * USD_EUR * q, 0) for q in QTYS])
    ws.append([])
    for line in [
        'Montaje: Economic PCBA para 5 y 100 uds, Standard para 1000; una cara; J1962 soldado a mano (16 juntas).',
        f'Piezas Extended: {totals[5]["ext"]} referencias, 3,07 $ cada una por pedido en Economic.',
        'PCB, conector, caja y envío son estimaciones: confirmar con la calculadora de JLCPCB al tener la placa.',
        'Fuente de tarifas de montaje: https://jlcpcb.com/help/article/pcb-assembly-price',
    ]:
        ws.append([line])
    ws.column_dimensions['A'].width = 48
    for col in 'BCD': ws.column_dimensions[col].width = 14
    # BOM sheet
    b = wb.create_sheet('Componentes')
    hdr = ['Referencia', 'Descripción', 'Cant./placa', 'LCSC', 'MPN JLCPCB', 'Stock', 'Tipo'] + \
          [f'USD/placa a {q} uds' for q in QTYS] + ['Nota']
    b.append(hdr)
    for c in b[1]: c.font = H; c.fill = fill
    for r in rows:
        b.append([r['ref'], r['desc'], r['n'], r['code'], r['mpn'], r['stock'], r['lib']] +
                 [round(r['unit'][q], 4) for q in QTYS] + [r['note']])
    for ref, desc, pr, note in OTHER:
        b.append([ref, desc, 1, '-', '-', '-', 'Externo'] + pr + [note])
    b.append(['Sin montar', 'J2, J3 (TC2030), J4: pads de prueba; NT1: puente de cobre', '', '', '', '', '', 0, 0, 0, ''])
    widths = [12, 52, 11, 11, 26, 10, 10, 16, 16, 16, 60]
    for i, w in enumerate(widths, 1):
        b.column_dimensions[get_column_letter(i)].width = w
    b.freeze_panes = 'A2'
    wb.save(sys.argv[2])
    for q in QTYS:
        print(q, {k: round(v, 2) for k, v in res[q].items()}, 'EUR', round(res[q]['total'] * USD_EUR, 2))
    print('extended', totals[5]['ext'], 'joints', totals[5]['joints'])
    for r in rows:
        if 'SIN STOCK' in r['note'] or 'POCO' in r['note']:
            print('!!', r['ref'], r['note'])


if __name__ == '__main__':
    main()
