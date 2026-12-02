<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">cfdi-lector</h1>

<p align="center">Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos.</p>

<p align="center">
  <a href="https://github.com/Cumplida/cfdi-lector/actions/workflows/ci.yml"><img alt="Pruebas" src="https://img.shields.io/github/actions/workflow/status/Cumplida/cfdi-lector/ci.yml?branch=main&label=pruebas&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
  <a href="https://github.com/Cumplida/cfdi-lector/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-MIT-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/cfdi-lector/blob/main/CHANGELOG.md"><img alt="Versión" src="https://img.shields.io/github/package-json/v/Cumplida/cfdi-lector?filename=js%2Fpackage.json&label=versi%C3%B3n&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/cfdi-lector/">Demostración en línea</a> ·
  <a href="#qué-lee">Qué lee</a> ·
  <a href="#avisos">Avisos</a> ·
  <a href="#límites">Límites</a> ·
  <a href="https://cumplida.github.io/xml-a-excel/">Convertir XML a Excel</a>
</p>
<!-- /cumplida:cabecera -->

## Para qué sirve y para quién

Lee el XML de un CFDI y lo entrega como datos: emisor, receptor, conceptos con sus impuestos, totales, CFDI
relacionados, timbre, complemento de pago, recibo de nómina e impuestos locales. Para quien programa un sistema que
recibe facturas (una conciliación, una contabilidad, un tablero) y necesita los datos sin escribir su propio lector, y
para el contador que quiere ver un XML ordenado sin instalar nada.

**Es tolerante:** nunca truena. Si el XML viene cortado, con montos con comas, en otra codificación o con un
complemento que no conoce, devuelve lo que pudo leer y una lista de `avisos` que dice qué no cuadró y dónde.

¿Necesita pasar cientos de XML a Excel sin programar? Use **[xml-a-excel](https://cumplida.github.io/xml-a-excel/)**,
que corre esta misma biblioteca en su navegador.

## Uso en cinco líneas

```js
import { leerCfdi } from 'cfdi-lector';
const r = leerCfdi(readFileSync('factura.xml'));   // texto o bytes
r.emisor.rfc;               // 'EMP991331AB1'
r.resumen.ivaTrasladado;    // 1520
r.avisos;                   // [] o [{ codigo: 'SIN_TIMBRE', mensaje: '…', ruta: 'Comprobante/Complemento' }]
```

### Instalación

Los paquetes todavía no se publican en npm ni en PyPI. Mientras tanto se instalan desde este repositorio:

```sh
git clone https://github.com/Cumplida/cfdi-lector.git && npm install ./cfdi-lector/js       # JavaScript (Node 18 o posterior)
pip install "git+https://github.com/Cumplida/cfdi-lector.git#subdirectory=python"          # Python (3.10 o posterior)
```

JavaScript no tiene dependencias: en el navegador usa `DOMParser` y en Node un lector XML propio de unas 200 líneas.
Python usa sólo la biblioteca estándar (y el mismo lector propio, no `xml.etree`, para que los dos lenguajes toleren los
mismos errores de la misma forma).

### Python

```python
from cfdi_lector import leer_cfdi

r = leer_cfdi(open("factura.xml", "rb").read())
r["pagos"]["pagos"][0]["documentos"][0]["impSaldoInsoluto"]   # 9066.66
```

Las claves del resultado son las mismas en los dos lenguajes (`tipoDeComprobante`, `subTotal`…), para que un JSON
sirva en ambos.

### Línea de comandos

```sh
npx cfdi-lector factura.xml --json
npx cfdi-lector carpeta/ --csv > cfdi.csv        # una fila por comprobante
python -m cfdi_lector factura.xml pago.xml --json
```

Sale con 0 si todos los archivos se leyeron como CFDI y con 1 si alguno no.

## Demostración en línea

[cumplida.github.io/cfdi-lector](https://cumplida.github.io/cfdi-lector/): abra un XML y vea sus datos ordenados y el
JSON completo. Todo corre en su navegador; el archivo no sale de su computadora.

## Qué lee

| | |
| --- | --- |
| Versiones | CFDI 4.0 y 3.3. Un 3.2 o anterior se lee hasta donde coincide y se avisa. |
| Tipos | Ingreso, egreso, traslado, nómina y pago (`I`, `E`, `T`, `N`, `P`). |
| Comprobante | Serie, folio, fecha, forma y método de pago, moneda y tipo de cambio, exportación, lugar de expedición, subtotal, descuento, total, información global (factura al público en general). |
| Emisor y receptor | RFC, nombre, régimen, uso del CFDI, domicilio fiscal, residencia fiscal y número de registro tributario. |
| Relacionados | Cada `CfdiRelacionado` con su tipo de relación (en 4.0 puede haber varios grupos). |
| Conceptos | Clave de producto o servicio, cantidad, unidad, descripción, valor unitario, importe, descuento, objeto de impuesto, traslados y retenciones del concepto, cuenta predial, pedimentos y «a cuenta de terceros». |
| Impuestos | Totales trasladados y retenidos y su desglose; un `resumen` con IVA por tasa (16, 8, 0 y base exenta), IEPS, ISR, IVA e IEPS retenidos e impuestos locales, sumados en millonésimas exactas. |
| Timbre Fiscal Digital | 1.1 (y 1.0): UUID, fecha de timbrado, RFC del proveedor de certificación y número de certificado del SAT. |
| Pagos 2.0 y 1.0 | Cada pago (fecha, forma, moneda, tipo de cambio, monto, número de operación, impuestos del pago) y cada documento relacionado (factura que paga, parcialidad, saldo anterior, pagado, saldo insoluto, equivalencia o tipo de cambio, impuestos del documento); los totales de la 2.0 y el monto total en pesos. |
| Nómina 1.2 | Tipo, fechas y días pagados; emisor (registro patronal) y receptor (CURP, NSS, número de empleado, puesto, periodicidad, salarios); percepciones con gravado y exento; deducciones; otros pagos con el subsidio causado; incapacidades; ISR retenido (deducciones de tipo 002). |
| Impuestos locales 1.0 | Traslados y retenciones locales (por ejemplo, el impuesto sobre hospedaje) con su tasa e importe. |
| Otros complementos | No los lee, pero los nombra en `complementos` (Carta Porte, comercio exterior…). La addenda se ignora y se marca en `addenda`. |

Los campos que el XML no trae llegan como `null`; los montos, como números. Los tipos de TypeScript vienen en el paquete
([`js/src/index.d.ts`](js/src/index.d.ts)).

### Avisos

Cada aviso trae un `codigo` para el programa, un `mensaje` en español para la persona y la `ruta` en el XML.

| Código | Cuándo |
| --- | --- |
| `VACIO`, `NO_ES_XML`, `NO_ES_CFDI` | El archivo está vacío, no es XML, o es XML pero no un comprobante (por ejemplo, un CFDI de retenciones). `ok` es `false`. |
| `XML_MAL_FORMADO` | Etiquetas sin cerrar, cruzadas o atributos sin comillas. Se devuelve lo que se alcanzó a leer. |
| `CODIFICACION` | Declara UTF-8 pero trae otra codificación (se lee como Windows-1252), o declara una que no se conoce. |
| `DOCTYPE_IGNORADO`, `ENTIDAD_DESCONOCIDA` | Trae `<!DOCTYPE>` o entidades propias: no se expanden (protege contra archivos que inflan la memoria). |
| `VERSION_NO_SOPORTADA`, `ESPACIO_DE_NOMBRES` | Versión distinta de 4.0 y 3.3, o espacio de nombres que no corresponde a la versión. |
| `FALTA_DATO`, `CLAVE_DESCONOCIDA`, `FECHA_INVALIDA` | Falta algo obligatorio, un tipo de comprobante fuera del catálogo, una fecha mal formada. |
| `MONTO_INVALIDO`, `MONTO_CON_FORMATO` | Un monto que no es número (queda `null`) o que trae comas o signo de pesos (se lee y se avisa). |
| `SIN_TIMBRE`, `UUID_INVALIDO` | Sin timbre fiscal digital (no tiene folio fiscal) o un UUID que no tiene la forma de uno. |
| `IMPUESTOS_SIN_RESUMEN` | No trae el nodo de impuestos del comprobante; el resumen se suma de los conceptos. |
| `TOTAL_NO_CUADRA` | Subtotal menos descuento más traslados menos retenciones (federales y locales) no da el total. |
| `SALDO_NO_CUADRA` | En un pago, saldo anterior menos pagado no da el saldo insoluto. |
| `VARIAS_NOMINAS`, `ENTRADA_INVALIDA`, `ERROR_INTERNO` | Más de un complemento de nómina (se lee el primero), entrada que no es texto ni bytes, o una falla del lector (no debería pasar; repórtela). |

## Fundamento legal

Textos leídos el 1 de diciembre de 2026 en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp):

- **Código Fiscal de la Federación, artículo 29**, texto vigente desde el 1 de enero de 2022 (DOF del 12 de noviembre
  de 2021): obliga a expedir el CFDI y a cumplir los requisitos del artículo 29-A y los que el SAT fije en reglas,
  «inclusive los complementos», con las especificaciones tecnológicas que publica.
- **Código Fiscal de la Federación, artículo 29-A**, texto vigente desde el 1 de enero de 2026 (DOF del 7 de noviembre
  de 2025): los requisitos del comprobante, que se asientan con los catálogos de esas especificaciones.

Las especificaciones son el **Anexo 20 de la Resolución Miscelánea Fiscal** y los esquemas XSD que el SAT publica. Los
nombres y la estructura que lee esta biblioteca salen de esos esquemas, descargados y revisados el 1 de diciembre de
2026 de `www.sat.gob.mx/sitio_internet/cfd/`:

- `4/cfdv40.xsd` (CFDI 4.0, espacio de nombres `http://www.sat.gob.mx/cfd/4`) y `3/cfdv33.xsd` (CFDI 3.3, `http://www.sat.gob.mx/cfd/3`).
- `TimbreFiscalDigital/TimbreFiscalDigitalv11.xsd`.
- `Pagos/Pagos20.xsd` (`http://www.sat.gob.mx/Pagos20`) y `Pagos/Pagos10.xsd` (`http://www.sat.gob.mx/Pagos`).
- `nomina/nomina12.xsd` (`http://www.sat.gob.mx/nomina12`).
- `implocal/implocal.xsd` (`http://www.sat.gob.mx/implocal`).
- `catalogos/catCFDI.xsd`, de donde se tomaron las claves de los catálogos que la biblioteca describe (tipo de
  comprobante, forma y método de pago, uso del CFDI, tipo de relación, régimen fiscal, objeto de impuesto, impuesto).

La biblioteca **lee** esa estructura: no la valida contra el esquema, no revisa reglas de
negocio del SAT (por ejemplo, que la forma de pago sea 99 cuando el método es PPD) y no decide si un CFDI es deducible.

## Límites

- **No valida el sello digital ni el certificado,** y no consulta al SAT si el CFDI está vigente o cancelado. Lo que lee
  es lo que el XML dice; un XML alterado se lee igual. Para el estatus está la consulta oficial del SAT.
- No valida contra el esquema XSD ni contra los catálogos completos; avisa sólo lo que impide leer o lo que no cuadra
  (totales y saldos).
- No lee CFDI de retenciones e información de pagos ni los complementos que no están en la tabla (los nombra).
- El `resumen` suma lo que el comprobante declara; no recalcula impuestos con la tasa ni redondea por concepto.
- La conversión del monto de un pago 1.0 en otra moneda a pesos usa el `TipoCambioP` del propio pago.

## Cómo citar

> Cumplida (2026). *cfdi-lector: lector de CFDI 4.0 y 3.3 para JavaScript y Python* (versión 0.1.0). https://github.com/Cumplida/cfdi-lector

También en [`CITATION.cff`](CITATION.cff).

## Desarrollo

```sh
cd js && node --test                                  # pruebas de JavaScript
cd python && python -m unittest discover -s tests     # pruebas de Python
python3 herramientas/sincronizar.py                   # copia la biblioteca y los ejemplos a docs/ y la licencia a cada paquete
```

Las dos versiones corren la misma batería, [`casos.json`](casos.json), sobre los CFDI de
[`ejemplos/`](ejemplos/): **todos son inventados** (RFC con fechas imposibles, UUID inventados, sellos y certificados
de texto falso) y no sirven ante el SAT. El CI compara además que las dos den exactamente el mismo JSON y el mismo CSV.
Cómo contribuir: [`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md). Seguridad:
[`SECURITY.md`](SECURITY.md).

## English summary

`cfdi-lector` reads a Mexican electronic invoice (CFDI 4.0 and 3.3: income, credit note, transfer, payroll and payment
receipts) and returns it as plain data, including the Timbre Fiscal Digital, Pagos 2.0/1.0, Nómina 1.2 and local taxes
complements, related CFDI and per-line taxes. It is tolerant: it never throws, and returns whatever it could read plus a
list of warnings. Zero dependencies: JavaScript (browser via `DOMParser`, Node 18+ via a small built-in XML reader) and
Python (standard library), sharing one test suite. It does not verify the digital seal or query SAT for the invoice
status. Not yet on npm or PyPI; install from this repository. MIT licensed. Made by [Cumplida](https://cumplida.com).

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [Convertir XML a Excel](https://cumplida.github.io/xml-a-excel/) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [rfc-mx](https://github.com/Cumplida/rfc-mx) | Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos. | Contadores y fiscalistas · Quienes programan |
| [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) | Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) | Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx) | Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT. | Contadores y fiscalistas · Quienes programan |
| [datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx) | Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [listas-69b-mx](https://github.com/Cumplida/listas-69b-mx) | Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial. | Contadores y fiscalistas · Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [MIT](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
