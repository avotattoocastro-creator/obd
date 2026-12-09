# Registro de cambios

Plantilla: fecha · rama · qué cambia · commits · ejecución de CI · nivel de validación.

## 2026-12-09 · `develop/obd` · Sistema de CI migrado de AVO
- Rama de integración `develop/obd`, `AGENTS.md`, `CLAUDE.md` y este registro.
- Workflows: `hw-esquema.yml`, `hw-existencias-jlc.yml`, `hw-cad.yml`, `fw-stm32.yml`, `fw-esp32.yml`,
  `app-android.yml`, `app-ios.yml`. Herramientas de PCB copiadas de la DOCK V1 en `hardware/kicad/tools/pcb`.
- Los workflows de firmware y apps terminan con un aviso mientras su carpeta no tenga proyecto.
- Validación: IMPLEMENTADO. Pendiente copiar los secretos de firma al repositorio.

## 2026-12-09 · `hardware/esquema-v1` · Esquema borrador del nodo v1
- Cuatro hojas (alimentación, MCU STM32H563, CAN + K-line, ESP32-C6 + USB-C), 103 componentes.
- CI: ERC de KiCad 9 sin errores (ejecución 48410262336), netlist igual al diseño.
- Validación: COMPILADO / CI. Placa NO VERIFICADA.

## 2026-12-09 · `claude/coste-hardware` · Coste del hardware y lista de componentes
- `hardware/kicad/tools/pcb/coste.py`: calcula el coste por unidad (5, 100 y 1000) con las existencias y precios de JLC
  (`out_stock/stock_jlc.json`) y la tarifa publicada de montaje JLCPCB; genera una hoja con Resumen y Componentes.
- Resultado: ≈54 € (5 uds), ≈23,6 € (100), ≈21,4 € (1000). PCB, caja, envío y conector J1962 son estimaciones.
- Validación: CALCULADO. Precios de componentes consultados en JLC el 2026-12-09.

## 2026-12-09 · `claude/coste-hardware` · Cambios de piezas por existencias y coste
- U4 STM32H563VIT6 → **VGT6** (mismo patillaje, 1 MB). U7/U8 → **TJA1462AT** (pin 5 VIO a 3V3 y pin 8 STB activo alto,
  confirmados en la hoja de datos de NXP). Q1 → equivalente VBsemi. SW1 TL3342 → **TS-1088** (pieza básica de JLC).
  Y2 32,768 kHz → huella **3215** (Epson FC-135, CL 7 pF). R21/R22 510 Ω → **2512 1 W** (más margen y existencias; pendiente CI).
- Sin cambiar: LED RGB (falta el patillaje del 1615) y buck LMR36510 (pocas existencias; requiere rediseño).
- Huella de la flash W25Q corregida a `SOIC-8_5.3x5.3mm_P1.27mm` (nombre de KiCad 9). `__pycache__` fuera del repositorio.
- Coste recalculado: sin cambio apreciable (≈54 € / 23,6 € / 21,4 €). R21/R22: UniOhm 25121WF5100T4E (C620888, 8160 uds).
- Validación: netlist local igual al diseño (103 componentes, BAD 0). ERC en CI.
