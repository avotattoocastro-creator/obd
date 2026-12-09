# Herramientas de PCB (KiCad 9 en GitHub Actions)

Copiadas del sistema de CI de la placa DOCK V1 de AVO. Se usarán al pasar del esquema a la PCB del nodo:

| Script | Qué hace |
| --- | --- |
| `ci_route.py` | Exporta la placa a Specctra DSN e importa la sesión de Freerouting (dentro de la imagen `kicad/kicad:9.0`) |
| `ci_kicad.py` | Rellena zonas con el rellenador de KiCad y guarda la información de la placa |
| `gate.py` | Puerta de fabricación: bloquea si DRC/ERC tienen errores o faltan conexiones; escribe el informe |
| `jlc.py` | BOM y CPL en formato JLCPCB |
| `stock_jlc.py` | Existencias, precio y tipo Basic/Extended en JLCPCB (`hw-existencias-jlc.yml`) |

`gate.py` y `ci_route.py` llevan aún nombres y comentarios de la DOCK: se adaptan al crear la PCB del nodo.
