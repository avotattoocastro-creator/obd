"""Netlist-level description of the obd dongle v1 schematic.

Each part: (ref, lib_id, value, footprint or None for library default, {pin: net}, sheet)
Net 'NC' -> no-connect flag. Power nets in POWER are drawn with power symbols.
"""

POWER = {'GND', '+3V3', '+5V'}

SHEETS = [
    ('alimentacion', 'Conector OBD y alimentacion'),
    ('mcu', 'MCU STM32H563, memoria y seguridad'),
    ('buses_obd', 'CAN y K-line'),
    ('radio_usb', 'Radio ESP32-C6 y USB-C'),
]

R0402 = 'Resistor_SMD:R_0402_1005Metric'
R0603 = 'Resistor_SMD:R_0603_1608Metric'
R1206 = 'Resistor_SMD:R_1206_3216Metric'
R2010 = 'Resistor_SMD:R_2010_5025Metric'
R2512 = 'Resistor_SMD:R_2512_6332Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SOD323 = 'Diode_SMD:D_SOD-323'

parts = []
_cnt = {}


def P(prefix, lib, value, fp, pins, sheet, mpn=''):
    _cnt[prefix] = _cnt.get(prefix, 0) + 1
    ref = f'{prefix}{_cnt[prefix]}'
    parts.append(dict(ref=ref, lib=lib, value=value, fp=fp, pins=pins, sheet=sheet, mpn=mpn))
    return ref


def R(val, a, b, sheet, fp=R0402):
    return P('R', 'Device:R', val, fp, {'1': a, '2': b}, sheet)


def C(val, a, b, sheet, fp=C0402):
    return P('C', 'Device:C', val, fp, {'1': a, '2': b}, sheet)


# ---------------------------------------------------------------- alimentacion
S = 'alimentacion'
P('J', 'obd:J1962_Male', 'J1962 macho', None, {
    '1': 'OBD_P1', '2': 'NC', '3': 'OBD_CAN2_H', '4': 'GND_CHASSIS', '5': 'GND',
    '6': 'OBD_CAN1_H', '7': 'OBD_K', '8': 'OBD_P8', '9': 'NC', '10': 'NC',
    '11': 'OBD_CAN2_L', '12': 'OBD_P12', '13': 'OBD_P13', '14': 'OBD_CAN1_L',
    '15': 'OBD_L', '16': 'VBAT_IN'}, S)
# pines reservados (SW-CAN, DoIP) llevados a pads de prueba para la v1
P('J', 'Connector:Conn_01x06_Pin', 'Reservado SWCAN/DoIP', 'Connector_PinHeader_1.27mm:PinHeader_1x06_P1.27mm_Vertical', {
    '1': 'OBD_P1', '2': 'OBD_P8', '3': 'OBD_P12', '4': 'OBD_P13', '5': 'GND', '6': 'VBAT'}, S)
P('NT', 'Device:NetTie_2', 'NetTie masa chasis', 'NetTie:NetTie-2_SMD_Pad0.5mm',
  {'1': 'GND_CHASSIS', '2': 'GND'}, S)
P('F', 'Device:Fuse', '1A lento', 'Fuse:Fuse_1206_3216Metric', {'1': 'VBAT_IN', '2': 'VBAT_F'}, S,
  mpn='Littelfuse 0466001')
P('D', 'Device:D_TVS', 'SMCJ26CA', 'Diode_SMD:D_SMC', {'1': 'VBAT_F', '2': 'GND'}, S)
# diodo ideal (proteccion inversion de polaridad)
P('U', 'Power_Management:LM74700', 'LM74700-Q1', 'Package_TO_SOT_SMD:SOT-23-6',
  {'1': 'LM74700_VCAP', '2': 'GND', '3': 'VBAT_F', '4': 'VBAT', '5': 'LM74700_GATE', '6': 'VBAT_F'}, S)
C('100nF', 'LM74700_VCAP', 'VBAT_F', S)
P('Q', 'Device:Q_NMOS_GDS', 'IPD50N06S4L-12-VB (60V)', 'Package_TO_SOT_SMD:TO-252-2',
  {'1': 'LM74700_GATE', '2': 'VBAT', '3': 'VBAT_F'}, S, mpn='VBsemi IPD50N06S4L-12-VB (LCSC C7428997)')
C('10uF 50V', 'VBAT', 'GND', S, C1206)
C('100nF 50V', 'VBAT', 'GND', S, C0603)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': 'VBAT_IN'}, S)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': 'VBAT'}, S)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': 'VBAT_F'}, S)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': 'GND'}, S)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': 'GND_CHASSIS'}, S)
# buck 5 V
P('U', 'Regulator_Switching:LMR36510ADDA', 'LMR36510ADDA', None, {
    '1': 'GND', '2': 'VBAT', '3': 'BUCK_EN', '4': 'BUCK_PG', '5': 'BUCK_FB',
    '6': 'BUCK_VCC', '7': 'BUCK_BOOT', '8': 'BUCK_SW', '9': 'GND'}, S)
R('100k', 'VBAT', 'BUCK_EN', S)
R('20k', 'BUCK_EN', 'GND', S)
R('100k', 'BUCK_PG', '+3V3', S)
C('4.7uF 50V', 'VBAT', 'GND', S, C1206)
C('4.7uF 50V', 'VBAT', 'GND', S, C1206)
C('1uF', 'BUCK_VCC', 'GND', S, C0603)
C('100nF', 'BUCK_BOOT', 'BUCK_SW', S)
P('L', 'Device:L', '22uH 1.5A', 'Inductor_SMD:L_Bourns_SRN6045TA', {'1': 'BUCK_SW', '2': '+5V'}, S)
R('100k 1%', '+5V', 'BUCK_FB', S)
R('24.9k 1%', 'BUCK_FB', 'GND', S)
C('22uF 10V', '+5V', 'GND', S, C0805)
C('22uF 10V', '+5V', 'GND', S, C0805)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': '+5V'}, S)
# LDO 3.3 V
P('U', 'Regulator_Linear:TLV75733PDBV', 'TLV75733PDBV', None,
  {'1': '+5V', '2': 'GND', '3': '+5V', '4': 'NC', '5': '+3V3'}, S)
C('1uF', '+5V', 'GND', S, C0603)
C('10uF', '+3V3', 'GND', S, C0805)
# medida de bateria (36 V -> 3.27 V)
R('100k 1%', 'VBAT', 'VBAT_SENSE', S)
R('10k 1%', 'VBAT_SENSE', 'GND', S)
C('100nF', 'VBAT_SENSE', 'GND', S)

# ---------------------------------------------------------------- mcu
S = 'mcu'
mcu = {
    # alimentacion
    '11': '+3V3', '28': '+3V3', '50': '+3V3', '75': '+3V3', '100': '+3V3', '6': '+3V3',
    '73': '+3V3', '22': '+3V3A', '21': '+3V3A', '20': 'GND', '19': 'GND',
    '10': 'GND', '27': 'GND', '49': 'GND', '74': 'GND', '99': 'GND',
    '48': 'VCAP1', '98': 'VCAP2', '14': 'NRST', '94': 'BOOT0',
    '12': 'HSE_IN', '13': 'HSE_OUT', '8': 'LSE_IN', '9': 'LSE_OUT',
    '72': 'SWDIO', '76': 'SWCLK', '89': 'SWO',
    '70': 'USB_DM', '71': 'USB_DP',
    '81': 'CAN1_RX', '82': 'CAN1_TX', '91': 'CAN2_RX', '92': 'CAN2_TX',
    '97': 'CAN1_S', '38': 'CAN2_S',
    '55': 'KLINE_TX', '56': 'KLINE_RX', '43': 'LLINE_RX', '5': 'LLINE_TX', '4': 'KLINE_PU_EN',
    '86': 'UART_ESP_TX', '87': 'UART_ESP_RX', '85': 'UART_ESP_RTS', '84': 'UART_ESP_CTS',
    '2': 'ESP_EN', '3': 'ESP_BOOT', '63': 'ESP_IRQ',
    '37': 'QSPI_CLK', '47': 'QSPI_NCS', '58': 'QSPI_IO0', '59': 'QSPI_IO1', '1': 'QSPI_IO2', '60': 'QSPI_IO3',
    '95': 'I2C_SCL', '96': 'I2C_SDA',
    '23': 'VBAT_SENSE',
    '40': 'LED_R', '42': 'LED_G', '44': 'LED_B', '7': 'BTN',
}
for n in range(1, 101):
    mcu.setdefault(str(n), 'NC')
# VGT6: mismo encapsulado y patillaje que VIT6, 1 MB de flash (VIT6 sin existencias en JLC)
P('U', 'MCU_ST_STM32H5:STM32H563VITx', 'STM32H563VGT6', None, mcu, S, mpn='STM32H563VGT6 (LCSC C18221950)')
for _ in range(5):
    C('100nF', '+3V3', 'GND', S)
C('4.7uF', '+3V3', 'GND', S, C0603)
C('100nF', '+3V3', 'GND', S)  # VDDUSB
P('FB', 'Device:FerriteBead_Small', 'BLM15AG121', 'Inductor_SMD:L_0402_1005Metric', {'1': '+3V3', '2': '+3V3A'}, S)
C('1uF', '+3V3A', 'GND', S)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': '+3V3A'}, S)
C('100nF', '+3V3A', 'GND', S)
C('2.2uF', 'VCAP1', 'GND', S, C0603)
C('2.2uF', 'VCAP2', 'GND', S, C0603)
C('100nF', 'NRST', 'GND', S)
R('10k', 'BOOT0', 'GND', S)
P('Y', 'Device:Crystal_GND24', '25MHz', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',
  {'1': 'HSE_IN', '2': 'GND', '3': 'HSE_OUT', '4': 'GND'}, S)
C('10pF', 'HSE_IN', 'GND', S)
C('10pF', 'HSE_OUT', 'GND', S)
P('Y', 'Device:Crystal', '32.768kHz 7pF', 'Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm',
  {'1': 'LSE_IN', '2': 'LSE_OUT'}, S, mpn='Epson FC-135 32.7680KA-AG3 (LCSC C7275970)')
C('6.8pF', 'LSE_IN', 'GND', S)
C('6.8pF', 'LSE_OUT', 'GND', S)
P('J', 'Connector:Conn_ARM_SWD_TagConnect_TC2030', 'SWD TC2030', None,
  {'1': '+3V3', '2': 'SWDIO', '3': 'NRST', '4': 'SWCLK', '5': 'GND', '6': 'SWO'}, S)
# memoria
P('U', 'Memory_Flash:W25Q128JVS', 'W25Q128JVSIQ', 'Package_SO:SOIC-8_5.275x5.275mm_P1.27mm', {
    '1': 'QSPI_NCS', '2': 'QSPI_IO1', '3': 'QSPI_IO2', '4': 'GND', '5': 'QSPI_IO0',
    '6': 'QSPI_CLK', '7': 'QSPI_IO3', '8': '+3V3'}, S)
C('100nF', '+3V3', 'GND', S)
R('10k', 'QSPI_NCS', '+3V3', S)
# elemento seguro
P('U', 'Security:ATECC608B-MAHDA', 'ATECC608B-MAHDA', None, {
    '1': 'NC', '2': 'NC', '3': 'NC', '4': 'GND', '5': 'I2C_SDA', '6': 'I2C_SCL', '7': 'NC', '8': '+3V3', '9': 'GND'}, S)
C('100nF', '+3V3', 'GND', S)
R('4.7k', 'I2C_SCL', '+3V3', S)
R('4.7k', 'I2C_SDA', '+3V3', S)
# LED y pulsador
P('D', 'Device:LED_RGBA', 'LED RGB anodo comun', 'LED_SMD:LED_RGB_1210',
  {'1': 'LED_R_K', '2': 'LED_G_K', '3': 'LED_B_K', '4': '+3V3'}, S)
R('1k', 'LED_R', 'LED_R_K', S)
R('1k', 'LED_G', 'LED_G_K', S)
R('1k', 'LED_B', 'LED_B_K', S)
P('SW', 'Switch:SW_Push', 'Pulsador TS-1088', 'Button_Switch_SMD:SW_SPST_TS-1088-xR020', {'1': 'BTN', '2': 'GND'}, S,
  mpn='XUNPU TS-1088-AR02016 (LCSC C720477)')
R('10k', 'BTN', '+3V3', S)
C('100nF', 'BTN', 'GND', S)

# ---------------------------------------------------------------- buses_obd
S = 'buses_obd'
for ch, (h, l) in {1: ('OBD_CAN1_H', 'OBD_CAN1_L'), 2: ('OBD_CAN2_H', 'OBD_CAN2_L')}.items():
    # TJA1462AT: pin 5 = VIO (3V3), pin 8 = STB activo alto (reposo hasta que el firmware lo baja)
    P('U', 'Interface_CAN_LIN:TJA1051T-3', 'TJA1462AT', None, {
        '1': f'CAN{ch}_TX', '2': 'GND', '3': '+5V', '4': f'CAN{ch}_RX', '5': '+3V3',
        '6': l, '7': h, '8': f'CAN{ch}_S'}, S, mpn='NXP TJA1462AT/0Z (LCSC C3234095)')
    C('100nF', '+5V', 'GND', S)
    C('100nF', '+3V3', 'GND', S)
    R('10k', f'CAN{ch}_S', '+3V3', S)  # en reposo (STB alto) hasta que el firmware arranca
    P('D', 'Power_Protection:NUP2105L', 'NUP2105L', None, {'1': h, '2': l, '3': 'GND'}, S)
# K-line
P('U', 'obd:L9637D', 'L9637D', None, {
    '1': 'KLINE_RX', '2': 'LLINE_RX', '3': '+3V3', '4': 'KLINE_TX', '5': 'GND',
    '6': 'OBD_K', '7': 'VBAT', '8': 'OBD_L'}, S)
C('100nF', '+3V3', 'GND', S)
C('100nF 50V', 'VBAT', 'GND', S, C0603)
# pull-up K/L de 510 ohm conmutable
P('Q', 'Device:Q_PMOS_GSD', 'DMP6050SSD / BSS84', SOT23, {'1': 'KPU_G', '2': 'VBAT', '3': 'KPU_SW'}, S)
R('10k', 'VBAT', 'KPU_G', S)
R('10k', 'KPU_G', 'KPU_DRV', S)
P('Q', 'Device:Q_NMOS_GSD', '2N7002', SOT23, {'1': 'KLINE_PU_EN', '2': 'GND', '3': 'KPU_DRV'}, S)
R('100k', 'KLINE_PU_EN', 'GND', S)
P('D', 'Device:D', 'BAS16', SOD323, {'1': 'KPU_D', '2': 'KPU_SW'}, S)
R('510 1W', 'KPU_D', 'OBD_K', S, R2512)
R('510 1W', 'KPU_D', 'OBD_L', S, R2512)
# excitacion L-line (init 5 baudios ISO 9141)
P('Q', 'Device:Q_NMOS_GSD', '2N7002', SOT23, {'1': 'LLINE_TX', '2': 'GND', '3': 'OBD_L'}, S)
R('100k', 'LLINE_TX', 'GND', S)
P('D', 'Device:D_TVS', 'ESD 24V bidir', SOD323, {'1': 'OBD_K', '2': 'GND'}, S)
P('D', 'Device:D_TVS', 'ESD 24V bidir', SOD323, {'1': 'OBD_L', '2': 'GND'}, S)

# ---------------------------------------------------------------- radio_usb
S = 'radio_usb'
P('U', 'obd:ESP32-C6-MINI-1', 'ESP32-C6-MINI-1-N4', None, {
    '3': '+3V3', **{str(n): 'GND' for n in [1, 2, 11, 14] + list(range(36, 54))},
    '8': 'ESP_EN', '23': 'ESP_BOOT', '22': 'ESP_IO8', '30': 'UART_ESP_TX', '31': 'UART_ESP_RX',
    '17': 'ESP_USB_DM', '18': 'ESP_USB_DP', '9': 'NC', '10': 'NC', '20': 'NC',
    '12': 'NC', '13': 'NC', '5': 'ESP_IRQ', '6': 'NC', '15': 'UART_ESP_RTS', '16': 'UART_ESP_CTS',
    '19': 'NC', '24': 'NC', '25': 'NC', '26': 'NC', '27': 'NC', '28': 'NC', '29': 'NC',
    '4': 'NC', '7': 'NC', '21': 'NC', '32': 'NC', '33': 'NC', '34': 'NC', '35': 'NC'}, S)
C('10uF', '+3V3', 'GND', S, C0805)
C('100nF', '+3V3', 'GND', S)
R('10k', 'ESP_EN', '+3V3', S)
C('1uF', 'ESP_EN', 'GND', S)
R('10k', 'ESP_BOOT', '+3V3', S)
R('10k', 'ESP_IO8', '+3V3', S)
P('J', 'Connector:Conn_01x06_Pin', 'Prog ESP32 (pads)', 'Connector_PinHeader_1.27mm:PinHeader_1x06_P1.27mm_Vertical', {
    '1': '+3V3', '2': 'ESP_EN', '3': 'ESP_BOOT', '4': 'ESP_USB_DM', '5': 'ESP_USB_DP', '6': 'GND'}, S)
# USB-C
P('J', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', {
    'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS',
    'A5': 'USB_CC1', 'B5': 'USB_CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM',
    'A8': 'NC', 'B8': 'NC', 'S1': 'GND'}, S)
R('5.1k', 'USB_CC1', 'GND', S)
R('5.1k', 'USB_CC2', 'GND', S)
P('U', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6', None, {
    '1': 'USB_DP', '2': 'GND', '3': 'USB_DM', '4': 'USB_DM', '5': 'VBUS', '6': 'USB_DP'}, S)
P('D', 'Device:D_Schottky', 'SS14', 'Diode_SMD:D_SMA', {'1': '+5V', '2': 'VBUS'}, S)
P('#FLG', 'power:PWR_FLAG', 'PWR_FLAG', None, {'1': 'VBUS'}, S)
