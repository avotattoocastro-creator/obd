# obd

Nodo de telemetría de vehículo: placa propia con bus CAN y apps móviles para visualizar datos.

| Carpeta | Contenido |
| --- | --- |
| `firmware/stm32` | Firmware principal (Rust embebido, STM32H5) |
| `firmware/esp32` | Firmware de radio BLE / Wi-Fi (ESP32-C6) |
| `hardware/kicad` | Esquemas y PCB (KiCad 9) |
| `hardware/freecad` | Caja y piezas mecánicas (FreeCAD) |
| `android` | App Android (Kotlin) |
| `ios` | App iPhone (Swift) |
| `docs` | Documentación técnica pública |

Los datos de configuración por vehículo, las claves y los certificados no forman parte de este repositorio.
