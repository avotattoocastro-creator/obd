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
