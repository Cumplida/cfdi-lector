"""Línea de comandos de cfdi-lector. Uso: cfdi-lector factura.xml [más.xml | carpeta ...] [--json | --csv]"""

from __future__ import annotations

import json
import os
import sys

from . import COLUMNAS, VERSION, a_fila, csv_linea, leer_cfdi

AYUDA = f"""cfdi-lector {VERSION}: lee CFDI 4.0 y 3.3 y los entrega como datos.

Uso:
  cfdi-lector factura.xml               JSON del comprobante
  cfdi-lector *.xml --csv > cfdi.csv    una fila por comprobante
  cfdi-lector carpeta/ --json           todos los .xml de la carpeta (sin subcarpetas)

Opciones:
  --json     JSON (por omisión). Con varios archivos, una lista.
  --csv      CSV con encabezados, una fila por comprobante.
  --ayuda    esta ayuda.

Sale con 0 si todos se leyeron como CFDI, 1 si alguno no, y 2 si faltan archivos.
No valida el sello ni consulta al SAT: lee lo que el XML dice."""


def _para_json(x):
    """Escribe 1160 y no 1160.0, como JavaScript, para que la salida sea idéntica."""
    if isinstance(x, float) and x.is_integer() and abs(x) < 1e15:
        return int(x)
    if isinstance(x, dict):
        return {k: _para_json(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_para_json(v) for v in x]
    return x


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if any(a in ("--ayuda", "--help", "-h") for a in args):
        print(AYUDA)
        return 0
    if "--version" in args:
        print(VERSION)
        return 0
    formato = "csv" if "--csv" in args else "json"
    rutas: list[str] = []
    for a in (x for x in args if not x.startswith("--")):
        if os.path.isdir(a):
            rutas += [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.lower().endswith(".xml")]
        elif os.path.exists(a):
            rutas.append(a)
        else:
            print(f"No existe: {a}", file=sys.stderr)
            return 2
    if not rutas:
        print(AYUDA, file=sys.stderr)
        return 2
    resultados = []
    for ruta in rutas:
        with open(ruta, "rb") as f:
            resultados.append((os.path.basename(ruta), leer_cfdi(f.read())))
    if formato == "csv":
        lineas = [csv_linea(COLUMNAS)] + [csv_linea(a_fila(r, archivo)) for archivo, r in resultados]
        sys.stdout.write("\n".join(lineas) + "\n")
    else:
        if len(resultados) == 1:
            salida = {"archivo": resultados[0][0], **resultados[0][1]}
        else:
            salida = [{"archivo": a, **r} for a, r in resultados]
        sys.stdout.write(json.dumps(_para_json(salida), ensure_ascii=False, indent=2) + "\n")
    return 0 if all(r["ok"] for _, r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
