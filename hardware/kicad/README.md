# hardware/kicad

Proyecto KiCad del nodo. Abrir `nodo_v1/obd.kicad_pro` con KiCad 9 (los ficheros se generaron en formato KiCad 7 y KiCad 9 los convierte al guardar).

Estado: **BETA, borrador de esquema**. Sin PCB, sin ficheros de fabricación.

## Hojas

| Hoja | Contenido |
| --- | --- |
| `alimentacion` | Conector J1962, fusible, TVS, diodo ideal LM74700 + MOSFET, buck LMR36510 a 5 V, LDO TLV75733 a 3,3 V, medida de VBAT |
| `mcu` | STM32H563VIT6 (LQFP-100), cristales 25 MHz y 32,768 kHz, SWD TC2030, flash W25Q128 por OCTOSPI, ATECC608B por I2C, LED RGB, pulsador |
| `buses_obd` | 2 transceptores CAN FD (huella SOIC-8 compatible TCAN1462-Q1 / TJA1463), K-line L9637D, pull-up 510 ohm conmutable, excitación L-line |
| `radio_usb` | ESP32-C6-MINI-1 por UART con control de flujo, USB-C con USBLC6-2SC6, pads de programación del ESP32 |

El esquema usa etiquetas globales en cada pin (estilo netlist). Se puede ordenar a mano en KiCad sin cambiar la conectividad.

## Asignación de pines del STM32H563VIT6

| Función | Pines |
| --- | --- |
| FDCAN1 (OBD 6/14) | PD0 RX, PD1 TX, PE0 modo silencioso/standby |
| FDCAN2 (OBD 3/11) | PB5 RX, PB6 TX, PE7 modo silencioso/standby |
| K-line (USART3) | PD8 TX, PD9 RX; PE5 activa pull-up; PE6 excita L; PE12 lee L |
| UART al ESP32-C6 (USART2) | PD5 TX, PD6 RX, PD4 RTS, PD3 CTS; PE3 EN, PE4 BOOT, PC6 IRQ |
| OCTOSPI1 flash | PB2 CLK, PB10 NCS, PD11/PD12/PE2/PD13 IO0-IO3 |
| I2C1 ATECC608B | PB8 SCL, PB9 SDA |
| USB | PA11 DM, PA12 DP |
| SWD | PA13, PA14, PB3 SWO, NRST |
| ADC | PA0 VBAT_SENSE (divisor 100k/10k, 36 V -> 3,27 V) |
| LED / pulsador | PE9, PE11, PE13 (TIM1 CH1-3); PC13 |

Reservados libres para DoIP (RMII) en una revisión futura: PA1, PA2, PA7, PC1, PC4, PC5, PB11, PB12, PB13.

## Regenerar y comprobar

`tools/design.py` describe cada componente y su red; `tools/gen.py` dibuja el esquema y `tools/check.py` compara el netlist exportado con el diseño. Una vez se edite el esquema a mano en KiCad, el esquema pasa a ser la fuente de verdad y no se debe regenerar encima.

```
python3 tools/gen.py nodo_v1
kicad-cli sch export netlist -o /tmp/obd.net nodo_v1/obd.kicad_sch
python3 tools/check.py /tmp/obd.net
```
