# cfdi-lector (JavaScript)

Lee un CFDI 4.0 o 3.3 y lo entrega como datos: comprobante, conceptos e impuestos, timbre, Pagos 2.0 y 1.0, Nómina
1.2 e impuestos locales. Nunca truena: lo que no pudo leer va en `avisos`. Sin dependencias; navegador y Node 18 o
posterior. No valida el sello ni consulta al SAT.

```js
import { leerCfdi } from 'cfdi-lector';
const r = leerCfdi(xmlComoTextoOBytes);
r.timbre.uuid; r.resumen.ivaTrasladado; r.avisos;
```

```sh
npx cfdi-lector factura.xml --json
npx cfdi-lector carpeta/ --csv > cfdi.csv
```

Documentación completa, campos y avisos: https://github.com/Cumplida/cfdi-lector

Licencia MIT. Hecho por [Cumplida](https://cumplida.com).
