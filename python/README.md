# cfdi-lector (Python)

Lee un CFDI 4.0 o 3.3 y lo entrega como datos: comprobante, conceptos e impuestos, timbre, Pagos 2.0 y 1.0, Nómina
1.2 e impuestos locales. Nunca truena: lo que no pudo leer va en `avisos`. Sólo biblioteca estándar; Python 3.10 o
posterior. No valida el sello ni consulta al SAT.

```python
from cfdi_lector import leer_cfdi

r = leer_cfdi(open("factura.xml", "rb").read())
r["timbre"]["uuid"], r["resumen"]["ivaTrasladado"], r["avisos"]
```

```sh
cfdi-lector factura.xml --json
cfdi-lector carpeta/ --csv > cfdi.csv
```

Documentación completa, campos y avisos: https://github.com/Cumplida/cfdi-lector

Licencia MIT. Hecho por [Cumplida](https://cumplida.com).
