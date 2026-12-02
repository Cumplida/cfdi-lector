# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/).

## Sin publicar

## [0.1.0] — 2026-12-01

Primera versión.

- Lectura de CFDI 4.0 y 3.3 de ingreso, egreso, traslado, nómina y pago: comprobante, información global, emisor,
  receptor, CFDI relacionados, conceptos con sus traslados y retenciones, impuestos del comprobante.
- Complementos: Timbre Fiscal Digital, Pagos 2.0 y 1.0, Nómina 1.2 e impuestos locales; los demás se nombran.
- Resumen de impuestos en millonésimas exactas: IVA por tasa y base exenta, IEPS, retenciones de ISR, IVA e IEPS
  (con el ISR de nómina) e impuestos locales.
- Tolerancia: nunca lanza; avisos con código, mensaje y ruta (XML mal formado, codificación, montos con formato, sin
  timbre, total o saldo que no cuadra, DOCTYPE sin expandir, entre otros).
- JavaScript sin dependencias (navegador con `DOMParser`, Node 18 o posterior con lector propio) y Python con la
  biblioteca estándar, con la misma batería `casos.json` y la misma salida.
- Línea de comandos con salida JSON o CSV, y página de demostración en `docs/`.
