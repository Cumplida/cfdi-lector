"""Copia los archivos que viven en más de un lugar (licencia, biblioteca para la página).

    python3 herramientas/sincronizar.py            copia
    python3 herramientas/sincronizar.py --revisar  sólo revisa; sale con 1 si algo difiere (lo usa el CI)
"""

import pathlib
import shutil
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# (origen, destino) relativos a la raíz del repositorio.
COPIAS = [
    ("LICENSE", "js/LICENSE"),
    ("LICENSE", "python/LICENSE"),
    ("js/src/index.js", "docs/lib/cfdi-lector.js"),
    ("ejemplos/ingreso-40.xml", "docs/ejemplos/ingreso-40.xml"),
    ("ejemplos/pago-40.xml", "docs/ejemplos/pago-40.xml"),
    ("ejemplos/nomina-40.xml", "docs/ejemplos/nomina-40.xml"),
]


def main() -> int:
    revisar = "--revisar" in sys.argv
    distintos = []
    for origen, destino in COPIAS:
        o, d = RAIZ / origen, RAIZ / destino
        if d.exists() and d.read_bytes() == o.read_bytes():
            continue
        if revisar:
            distintos.append(destino)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(o, d)
            print(f"copiado {origen} -> {destino}")
    if distintos:
        print("Difieren de su origen (corra herramientas/sincronizar.py):", ", ".join(distintos))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
