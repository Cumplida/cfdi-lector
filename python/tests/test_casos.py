"""Corre la batería compartida casos.json (la misma que corre JavaScript) y prueba la línea de comandos."""

import io
import json
import pathlib
import sys
import unittest
from contextlib import redirect_stdout

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(AQUI.parent / "src"))

from cfdi_lector import COLUMNAS, a_fila, describir, leer_cfdi  # noqa: E402
from cfdi_lector.__main__ import main  # noqa: E402

CASOS = json.loads((RAIZ / "casos.json").read_text(encoding="utf-8"))["casos"]


def valor_en(obj, ruta):
    actual = obj
    for parte in ruta.split("."):
        if actual is None:
            return None
        if parte == "length" and isinstance(actual, (list, str)):
            actual = len(actual)
        elif isinstance(actual, list):
            i = int(parte)
            actual = actual[i] if i < len(actual) else None
        elif isinstance(actual, dict):
            actual = actual.get(parte)
        else:
            return None
    return actual


class Casos(unittest.TestCase):
    pass


def _hacer(caso):
    def prueba(self):
        entrada = (RAIZ / caso["archivo"]).read_bytes() if "archivo" in caso else caso["texto"]
        r = leer_cfdi(entrada)
        json.dumps(r)
        for ruta, esperado in caso.get("espera", {}).items():
            valor = valor_en(r, ruta)
            if isinstance(esperado, (int, float)) and not isinstance(esperado, bool) and isinstance(valor, (int, float)) and not isinstance(valor, bool):
                self.assertLess(abs(valor - esperado), 1e-9, f"{ruta}: se esperaba {esperado} y salió {valor}")
            else:
                self.assertEqual(valor, esperado, f"{ruta}: se esperaba {esperado!r} y salió {valor!r}")
        codigos = [a["codigo"] for a in r["avisos"]]
        for c in caso.get("avisos", []):
            self.assertIn(c, codigos, f"falta el aviso {c}; salieron: {codigos}")
        if caso.get("sinAvisos"):
            self.assertEqual(codigos, [], f"no debía haber avisos: {codigos}")
    return prueba


for n, caso in enumerate(CASOS):
    setattr(Casos, f"test_{n:02d}", _hacer(caso))
    getattr(Casos, f"test_{n:02d}").__doc__ = caso["nombre"]


class Otros(unittest.TestCase):
    def test_texto_y_bytes_dan_lo_mismo(self):
        b = (RAIZ / "ejemplos/pago-40.xml").read_bytes()
        self.assertEqual(leer_cfdi(b), leer_cfdi(b.decode("utf-8")))

    def test_nunca_lanza(self):
        for x in [None, 42, {}, "<", "<<<>>>", '<a b="', "<?xml", "<!DOCTYPE", "&amp;", "<a><b></a>", "\x00"]:
            r = leer_cfdi(x)
            self.assertIsInstance(r["ok"], bool)
        profundo = "<a>" * 20000 + "</a>" * 20000
        self.assertFalse(leer_cfdi(profundo)["ok"])

    def test_a_fila_y_describir(self):
        r = leer_cfdi((RAIZ / "ejemplos/ingreso-40.xml").read_bytes())
        fila = a_fila(r, "ingreso-40.xml")
        self.assertEqual(len(fila), len(COLUMNAS))
        self.assertEqual(fila[COLUMNAS.index("total")], "11590")
        self.assertEqual(fila[COLUMNAS.index("iva_trasladado")], "1520")
        self.assertEqual(describir("usoCFDI", "G03"), "G03 Gastos en general")

    def test_linea_de_comandos(self):
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = main([str(RAIZ / "ejemplos"), "--csv"])
        lineas = salida.getvalue().strip().split("\n")
        self.assertEqual(codigo, 0)
        self.assertEqual(lineas[0], ",".join(COLUMNAS))
        self.assertEqual(len(lineas), 10)
        salida = io.StringIO()
        with redirect_stdout(salida):
            main([str(RAIZ / "ejemplos/nomina-40.xml"), "--json"])
        datos = json.loads(salida.getvalue())
        self.assertEqual(datos["nomina"]["isrRetenido"], 650)


if __name__ == "__main__":
    unittest.main()
