# Instrucciones para asistentes (Claude, ChatGPT/Codex y otros)

GitHub es la **única fuente compartida**: lo que no esté en la rama no existe para el siguiente asistente.
Responde y documenta en **español**.

## Reglas
1. Rama de integración: **`develop/obd`**. `main` solo guarda la estructura inicial.
2. Ramas cortas por tarea que salen de `develop/obd` y vuelven por PR con *merge commit*:
   `feat/<módulo>-<tema>`, `fix/<módulo>-<tema>`, `hardware/<tema>`, `ci/<tema>` (o `claude/<tema>`).
3. **Cada cambio se documenta en `docs/REGISTRO_DE_CAMBIOS.md`** (entrada arriba), con commits, ejecución de CI y nivel
   de validación.
4. Niveles de validación separados: IMPLEMENTADO · COMPILADO / CI (número de ejecución y SHA) · PROBADO FÍSICAMENTE
   (placa, versión, evidencia). Sin prueba física: **NO VERIFICADO**.
5. Al cambiar una versión, actualizar `docs/ESTADO_DESARROLLO_Y_VERSIONES.md`.
6. Antes de generar ficheros de fabricación (Gerber, BOM/CPL, STEP/STL finales) o pedir placas: confirmar con el usuario.

## Secretos (repositorio público)
- **Prohibido subir:** `*.jks`, `*.keystore`, `*.p12`, `*.p8`, `*.mobileprovision`, `*.pem` con clave privada, `.env`,
  claves de dispositivo, certificados de fábrica y **datos de configuración por vehículo** (perfiles). Viven fuera de
  este repositorio.
- Firma de APK (`AVO_KEYSTORE_BASE64`, `AVO_KEYSTORE_PASSWORD`, `AVO_KEY_ALIAS`, `AVO_KEY_PASSWORD`) y App Store Connect
  (`ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8_BASE64`, `APPLE_TEAM_ID`): solo como GitHub Secrets.
- No modificar workflows, firmas, `Info.plist` ni el número de build de TestFlight sin avisar al usuario.

## Componentes y CI (GitHub Actions)
Todo se compila y verifica en GitHub. Los workflows se disparan con push filtrado por carpeta (`paths:`) y guardan los
resultados en la propia rama (`out/`, commits de `avo-cad-bot` con `[skip ci]`).

| Carpeta | Qué es | Workflow |
| --- | --- | --- |
| `hardware/kicad/nodo_v1` | Esquema KiCad 9 del nodo | `hw-esquema.yml` (ERC, PDF, netlist, BOM) |
| `hardware/kicad/tools/pcb` | Ruteado, DRC, puerta de fabricación, BOM/CPL JLCPCB | se activa con la PCB |
| `hardware/kicad/tools/pcb/stock_lista.txt` | Piezas a consultar | `hw-existencias-jlc.yml` |
| `hardware/freecad` | Caja (scripts CadQuery) | `hw-cad.yml` (STEP/STL) |
| `firmware/stm32` | Firmware principal, Rust embebido | `fw-stm32.yml` |
| `firmware/esp32` | Radio BLE / Wi-Fi, ESP-IDF | `fw-esp32.yml` |
| `android` | App Android (Kotlin) | `app-android.yml` |
| `ios` | App iPhone (Swift, XcodeGen) | `app-ios.yml` (TestFlight a mano) |
