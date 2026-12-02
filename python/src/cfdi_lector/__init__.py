"""cfdi-lector: lee un CFDI (versiones 4.0 y 3.3) y lo entrega como datos.

Sólo biblioteca estándar. No valida el sello ni consulta al SAT: lee lo que el XML dice.
Da exactamente el mismo resultado que la versión de JavaScript (js/src/index.js): casos.json lo prueba.
Las claves del resultado son las mismas que en JavaScript (camelCase), para que un JSON sirva en los dos lenguajes.
"""

from __future__ import annotations

import re
from typing import Any

__version__ = "0.1.0"
VERSION = __version__

__all__ = ["leer_cfdi", "describir", "catalogos", "a_fila", "csv_linea", "formato_numero", "COLUMNAS", "VERSION"]

NS_CFD4 = "http://www.sat.gob.mx/cfd/4"
NS_CFD3 = "http://www.sat.gob.mx/cfd/3"

catalogos: dict[str, dict[str, str]] = {
    "tipoDeComprobante": {"I": "Ingreso", "E": "Egreso", "T": "Traslado", "N": "Nómina", "P": "Pago"},
    "impuesto": {"001": "ISR", "002": "IVA", "003": "IEPS"},
    "metodoPago": {"PUE": "Pago en una sola exhibición", "PPD": "Pago en parcialidades o diferido"},
    "formaPago": {
        "01": "Efectivo", "02": "Cheque nominativo", "03": "Transferencia electrónica de fondos", "04": "Tarjeta de crédito",
        "05": "Monedero electrónico", "06": "Dinero electrónico", "08": "Vales de despensa", "12": "Dación en pago",
        "13": "Pago por subrogación", "14": "Pago por consignación", "15": "Condonación", "17": "Compensación",
        "23": "Novación", "24": "Confusión", "25": "Remisión de deuda", "26": "Prescripción o caducidad",
        "27": "A satisfacción del acreedor", "28": "Tarjeta de débito", "29": "Tarjeta de servicios",
        "30": "Aplicación de anticipos", "31": "Intermediario pagos", "99": "Por definir",
    },
    "usoCFDI": {
        "G01": "Adquisición de mercancías", "G02": "Devoluciones, descuentos o bonificaciones", "G03": "Gastos en general",
        "I01": "Construcciones", "I02": "Mobiliario y equipo de oficina por inversiones", "I03": "Equipo de transporte",
        "I04": "Equipo de cómputo y accesorios", "I05": "Dados, troqueles, moldes, matrices y herramental",
        "I06": "Comunicaciones telefónicas", "I07": "Comunicaciones satelitales", "I08": "Otra maquinaria y equipo",
        "D01": "Honorarios médicos, dentales y gastos hospitalarios", "D02": "Gastos médicos por incapacidad o discapacidad",
        "D03": "Gastos funerales", "D04": "Donativos",
        "D05": "Intereses reales efectivamente pagados por créditos hipotecarios (casa habitación)",
        "D06": "Aportaciones voluntarias al SAR", "D07": "Primas por seguros de gastos médicos",
        "D08": "Gastos de transportación escolar obligatoria",
        "D09": "Depósitos en cuentas para el ahorro, primas que tengan como base planes de pensiones",
        "D10": "Pagos por servicios educativos (colegiaturas)", "P01": "Por definir", "S01": "Sin efectos fiscales",
        "CP01": "Pagos", "CN01": "Nómina",
    },
    "tipoRelacion": {
        "01": "Nota de crédito de los documentos relacionados", "02": "Nota de débito de los documentos relacionados",
        "03": "Devolución de mercancía sobre facturas o traslados previos", "04": "Sustitución de los CFDI previos",
        "05": "Traslados de mercancías facturados previamente", "06": "Factura generada por los traslados previos",
        "07": "CFDI por aplicación de anticipo", "08": "Factura generada por pagos en parcialidades",
        "09": "Factura generada por pagos diferidos",
    },
    "regimenFiscal": {
        "601": "General de Ley Personas Morales", "603": "Personas Morales con Fines no Lucrativos",
        "605": "Sueldos y Salarios e Ingresos Asimilados a Salarios", "606": "Arrendamiento",
        "607": "Régimen de Enajenación o Adquisición de Bienes", "608": "Demás ingresos", "609": "Consolidación",
        "610": "Residentes en el Extranjero sin Establecimiento Permanente en México",
        "611": "Ingresos por Dividendos (socios y accionistas)",
        "612": "Personas Físicas con Actividades Empresariales y Profesionales", "614": "Ingresos por intereses",
        "615": "Régimen de los ingresos por obtención de premios", "616": "Sin obligaciones fiscales",
        "620": "Sociedades Cooperativas de Producción que optan por diferir sus ingresos", "621": "Incorporación Fiscal",
        "622": "Actividades Agrícolas, Ganaderas, Silvícolas y Pesqueras", "623": "Opcional para Grupos de Sociedades",
        "624": "Coordinados",
        "625": "Régimen de las Actividades Empresariales con ingresos a través de Plataformas Tecnológicas",
        "626": "Régimen Simplificado de Confianza", "628": "Hidrocarburos",
        "629": "De los Regímenes Fiscales Preferentes y de las Empresas Multinacionales",
        "630": "Enajenación de acciones en bolsa de valores",
    },
    "objetoImp": {
        "01": "No objeto de impuesto", "02": "Sí objeto de impuesto",
        "03": "Sí objeto del impuesto y no obligado al desglose", "04": "Sí objeto del impuesto y no causa impuesto",
        "05": "Sí objeto del impuesto, IVA crédito PODEBI", "06": "Sí objeto del IVA, no traslado IVA",
        "07": "No traslado del IVA, sí desglose IEPS", "08": "No traslado del IVA, no desglose IEPS",
    },
}


def describir(catalogo: str, clave: Any) -> str:
    """Devuelve «clave descripción» (o sólo la clave si no está en el catálogo)."""
    if clave is None or clave == "":
        return ""
    nombre = catalogos.get(catalogo, {}).get(clave)
    return f"{clave} {nombre}" if nombre else str(clave)


# ---------------------------------------------------------------------------------------------------------------
# De bytes a texto
# ---------------------------------------------------------------------------------------------------------------


def _aviso(avisos: list, codigo: str, mensaje: str, ruta: str = "") -> None:
    avisos.append({"codigo": codigo, "mensaje": mensaje, "ruta": ruta or ""})


def _cp1252(b: bytes) -> str:
    try:
        return b.decode("cp1252")
    except UnicodeDecodeError:
        return b.decode("latin-1")


def _utf8(b: bytes, avisos: list) -> str:
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        _aviso(avisos, "CODIFICACION", "El archivo dice ser UTF-8 pero trae caracteres de otra codificación; se leyó como Windows-1252 (los acentos pueden verse distintos).")
        return _cp1252(b)


def _decodificar(entrada: Any, avisos: list) -> str:
    if isinstance(entrada, str):
        return entrada[1:] if entrada.startswith("﻿") else entrada
    if isinstance(entrada, (bytes, bytearray, memoryview)):
        b = bytes(entrada)
    else:
        _aviso(avisos, "ENTRADA_INVALIDA", "La entrada no es texto ni bytes; se esperaba el contenido del XML.")
        return ""
    if b[:3] == b"\xef\xbb\xbf":
        return _utf8(b[3:], avisos)
    if b[:2] == b"\xff\xfe":
        return b[2:].decode("utf-16-le", errors="replace")
    if b[:2] == b"\xfe\xff":
        return b[2:].decode("utf-16-be", errors="replace")
    cabeza = b[:200].decode("latin-1")
    m = re.search(r"""encoding\s*=\s*["']([A-Za-z0-9._-]+)["']""", cabeza)
    declarada = m.group(1).lower() if m else "utf-8"
    if declarada in ("iso-8859-1", "latin1", "latin-1", "windows-1252", "cp1252", "iso8859-1"):
        return _cp1252(b)
    if declarada not in ("utf-8", "utf8"):
        _aviso(avisos, "CODIFICACION", f"El XML declara la codificación «{declarada}»; se leyó como UTF-8.")
    return _utf8(b, avisos)


# ---------------------------------------------------------------------------------------------------------------
# Lector XML mínimo y tolerante (el mismo algoritmo que js/src/index.js)
# ---------------------------------------------------------------------------------------------------------------

_ENTIDADES = {"lt": "<", "gt": ">", "amp": "&", "quot": '"', "apos": "'"}
_RE_ENTIDAD = re.compile(r"&(#x[0-9a-fA-F]+|#[0-9]+|[A-Za-z][A-Za-z0-9]*);")


def _entidades(s: str, avisos: list) -> str:
    if "&" not in s:
        return s

    def cambio(m: re.Match) -> str:
        e = m.group(1)
        if e[0] == "#":
            cp = int(e[2:], 16) if e[1] in "xX" else int(e[1:])
            if 0 < cp <= 0x10FFFF:
                return chr(cp)
            return m.group(0)
        if e in _ENTIDADES:
            return _ENTIDADES[e]
        _aviso(avisos, "ENTIDAD_DESCONOCIDA", f"La entidad «&{e};» no es de XML; se dejó tal cual.")
        return m.group(0)

    return _RE_ENTIDAD.sub(cambio, s)


def _es_espacio(c: str) -> bool:
    return c.isspace()


def _nodo(qname: str) -> dict:
    dp = qname.find(":")
    return {
        "nombre": qname if dp == -1 else qname[dp + 1:],
        "prefijo": "" if dp == -1 else qname[:dp],
        "qname": qname,
        "ns": None,
        "atributos": {},
        "decl": {},
        "hijos": [],
        "texto": "",
    }


def _parsear(texto: str, avisos: list) -> dict:
    documento = {"nombre": "#documento", "prefijo": "", "qname": "", "ns": None, "atributos": {}, "decl": {}, "hijos": [], "texto": ""}
    pila = [documento]
    n = len(texto)
    i = 0
    estado = {"mal": False}

    def marcar_mal(mensaje: str) -> None:
        if not estado["mal"]:
            _aviso(avisos, "XML_MAL_FORMADO", mensaje)
        estado["mal"] = True

    def agregar_texto(t: str) -> None:
        cima = pila[-1]
        if cima is not documento:
            cima["texto"] += t

    while i < n:
        lt = texto.find("<", i)
        if lt == -1:
            agregar_texto(_entidades(texto[i:], avisos))
            break
        if lt > i:
            agregar_texto(_entidades(texto[i:lt], avisos))
        if texto.startswith("<!--", lt):
            f = texto.find("-->", lt + 4)
            i = n if f == -1 else f + 3
            continue
        if texto.startswith("<![CDATA[", lt):
            f = texto.find("]]>", lt + 9)
            agregar_texto(texto[lt + 9: n if f == -1 else f])
            i = n if f == -1 else f + 3
            continue
        if texto.startswith("<?", lt):
            f = texto.find("?>", lt + 2)
            i = n if f == -1 else f + 2
            continue
        if texto.startswith("<!", lt):
            j = lt + 2
            prof = 0
            while j < n:
                c = texto[j]
                if c == "[":
                    prof += 1
                elif c == "]":
                    prof -= 1
                elif c == ">" and prof <= 0:
                    break
                j += 1
            _aviso(avisos, "DOCTYPE_IGNORADO", "El XML trae una declaración <!DOCTYPE>; se ignoró (un CFDI no la lleva y sus entidades no se expanden).")
            i = j + 1
            continue
        if lt + 1 < n and texto[lt + 1] == "/":
            f = texto.find(">", lt)
            nombre = texto[lt + 2: n if f == -1 else f].strip()
            i = n if f == -1 else f + 1
            k = len(pila) - 1
            while k > 0 and pila[k]["qname"] != nombre:
                k -= 1
            if k == 0:
                marcar_mal(f"Hay una etiqueta de cierre </{nombre}> sin su apertura.")
                continue
            if k != len(pila) - 1:
                marcar_mal(f"La etiqueta <{pila[-1]['qname']}> no se cerró antes de </{nombre}>.")
            del pila[k:]
            continue
        j = lt + 1
        while j < n and not _es_espacio(texto[j]) and texto[j] != ">" and texto[j] != "/":
            j += 1
        qname = texto[lt + 1: j]
        if not qname:
            agregar_texto("<")
            i = lt + 1
            marcar_mal("Hay un «<» suelto que no abre ninguna etiqueta.")
            continue
        crudos: list[tuple[str, str]] = []
        cerrada = False
        terminada = False
        while j < n:
            while j < n and _es_espacio(texto[j]):
                j += 1
            if j < n and texto[j] == ">":
                j += 1
                terminada = True
                break
            if j < n and texto[j] == "/" and j + 1 < n and texto[j + 1] == ">":
                j += 2
                cerrada = True
                terminada = True
                break
            if j < n and texto[j] == "/":
                j += 1
                continue
            a0 = j
            while j < n and not _es_espacio(texto[j]) and texto[j] != "=" and texto[j] != ">" and not (texto[j] == "/" and j + 1 < n and texto[j + 1] == ">"):
                j += 1
            nombre_attr = texto[a0:j]
            while j < n and _es_espacio(texto[j]):
                j += 1
            if j >= n or texto[j] != "=":
                if nombre_attr:
                    marcar_mal(f"El atributo «{nombre_attr}» de <{qname}> no tiene valor.")
                    crudos.append((nombre_attr, ""))
                continue
            j += 1
            while j < n and _es_espacio(texto[j]):
                j += 1
            comilla = texto[j] if j < n else ""
            if comilla in ('"', "'"):
                f = texto.find(comilla, j + 1)
                if f == -1:
                    marcar_mal(f"El valor del atributo «{nombre_attr}» de <{qname}> no cierra sus comillas.")
                    valor = texto[j + 1:]
                    j = n
                else:
                    valor = texto[j + 1: f]
                    j = f + 1
            else:
                v0 = j
                while j < n and not _es_espacio(texto[j]) and texto[j] != ">":
                    j += 1
                valor = texto[v0:j]
                marcar_mal(f"El valor del atributo «{nombre_attr}» de <{qname}> no va entre comillas.")
            valor = valor.replace("\t", " ").replace("\n", " ").replace("\r", " ")
            crudos.append((nombre_attr, _entidades(valor, avisos)))
        if not terminada:
            marcar_mal(f"La etiqueta <{qname}> no termina con «>».")
        nodo = _nodo(qname)
        for k, v in crudos:
            if k == "xmlns":
                nodo["decl"][""] = v
            elif k.startswith("xmlns:"):
                nodo["decl"][k[6:]] = v
            else:
                p = k.find(":")
                local = k if p == -1 else k[p + 1:]
                if local not in nodo["atributos"]:
                    nodo["atributos"][local] = v
        pila[-1]["hijos"].append(nodo)
        if not cerrada:
            pila.append(nodo)
        i = j
    if len(pila) > 1:
        marcar_mal(f"El documento termina sin cerrar <{pila[-1]['qname']}>.")
    cola = [(documento, {})]
    while cola:
        nodo, mapa = cola.pop()
        propio = {**mapa, **nodo["decl"]} if nodo["decl"] else mapa
        if nodo is not documento:
            nodo["ns"] = propio.get(nodo["prefijo"])
        for h in nodo["hijos"]:
            cola.append((h, propio))
    return documento


# ---------------------------------------------------------------------------------------------------------------
# Utilidades sobre el árbol
# ---------------------------------------------------------------------------------------------------------------


def _hijos(nodo: dict | None, nombre: str) -> list:
    if not nodo:
        return []
    exactos = [h for h in nodo["hijos"] if h["nombre"] == nombre]
    if exactos:
        return exactos
    bajo = nombre.lower()
    return [h for h in nodo["hijos"] if h["nombre"].lower() == bajo]


def _hijo(nodo: dict | None, nombre: str) -> dict | None:
    hs = _hijos(nodo, nombre)
    return hs[0] if hs else None


def _attr(nodo: dict | None, nombre: str) -> str | None:
    if not nodo:
        return None
    a = nodo["atributos"]
    if nombre in a:
        v = a[nombre]
    else:
        v = None
        bajo = nombre.lower()
        for k in a:
            if k.lower() == bajo:
                v = a[k]
                break
    if v is None:
        return None
    return v.strip()


_NUMERO = re.compile(r"^-?\d+(\.\d+)?$")
_NUMERO_PUNTO = re.compile(r"^-?\d*\.\d+$")


def _a_millonesimas(s: str) -> int:
    neg = s[0] == "-"
    t = s[1:] if neg else s
    punto = t.find(".")
    ent = t if punto == -1 else t[:punto]
    dec = "" if punto == -1 else t[punto + 1:]
    v = int(ent or "0") * 1000000 + int((dec + "000000")[:6])
    if len(dec) > 6 and dec[6] >= "5":
        v += 1
    return -v if neg else v


def _de_millonesimas(m: int) -> float:
    return float(m) / 1e6


def _monto(nodo: dict | None, nombre: str, ruta: str, avisos: list) -> tuple[float | None, int | None]:
    s = _attr(nodo, nombre)
    if s is None or s == "":
        return None, None
    limpio = s
    if not _NUMERO.match(limpio):
        sin_formato = re.sub(r"[\s,$]", "", s)
        if _NUMERO.match(sin_formato) or _NUMERO_PUNTO.match(sin_formato):
            limpio = re.sub(r"^(-?)\.", r"\g<1>0.", sin_formato) if (_NUMERO_PUNTO.match(sin_formato) and not _NUMERO.match(sin_formato)) else sin_formato
            _aviso(avisos, "MONTO_CON_FORMATO", f"«{s}» trae signos o separadores que el estándar no admite; se leyó como {limpio}.", f"{ruta}/@{nombre}")
        else:
            _aviso(avisos, "MONTO_INVALIDO", f"«{s}» no es un número; se dejó vacío.", f"{ruta}/@{nombre}")
            return None, None
    return float(limpio), _a_millonesimas(limpio)


def _n(nodo, nombre, ruta, avisos):
    return _monto(nodo, nombre, ruta, avisos)[0]


def _entero(nodo, nombre, ruta, avisos):
    s = _attr(nodo, nombre)
    if s is None or s == "":
        return None
    if not re.match(r"^-?\d+$", s):
        _aviso(avisos, "MONTO_INVALIDO", f"«{s}» no es un número entero; se dejó vacío.", f"{ruta}/@{nombre}")
        return None
    return int(s)


def _tasa_como_porcentaje(m: int | None) -> str:
    if m is None:
        return ""
    neg = m < 0
    a = -m if neg else m
    ent = a // 10000
    dec = str(a % 10000).rjust(4, "0").rstrip("0")
    return ("-" if neg else "") + str(ent) + ("." + dec if dec else "")


def _div_trunc(a: int, b: int) -> int:
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def _fmt(x: float | None) -> str:
    """Número como lo escribe JavaScript (shortest round-trip, sin «.0»)."""
    if x is None:
        return ""
    s = repr(float(x))
    if s.endswith(".0"):
        s = s[:-2]
    return s


# ---------------------------------------------------------------------------------------------------------------
# Lectura del comprobante
# ---------------------------------------------------------------------------------------------------------------

_IMPUESTO_POR_NOMBRE = {"ISR": "001", "IVA": "002", "IEPS": "003"}


def _clave_impuesto(v: str | None) -> str | None:
    if v is None:
        return None
    return _IMPUESTO_POR_NOMBRE.get(v.upper(), v)


def _impuestos_de(nodo_imp: dict | None, ruta: str, avisos: list, sufijo: str) -> dict:
    traslados: list = []
    retenciones: list = []
    if not nodo_imp:
        return {"traslados": traslados, "retenciones": retenciones}
    for k, t in enumerate(_hijos(_hijo(nodo_imp, "Traslados" + sufijo), "Traslado" + sufijo)):
        r = f"{ruta}/Traslados{sufijo}/Traslado{sufijo}[{k + 1}]"
        base = _monto(t, "Base" + sufijo, r, avisos)
        tasa = _monto(t, "TasaOCuota" + sufijo, r, avisos)
        imp = _monto(t, "Importe" + sufijo, r, avisos)
        traslados.append({"base": base[0], "impuesto": _attr(t, "Impuesto" + sufijo), "tipoFactor": _attr(t, "TipoFactor" + sufijo),
                          "tasaOCuota": tasa[0], "importe": imp[0], "_m": {"base": base[1], "tasa": tasa[1], "importe": imp[1]}})
    for k, t in enumerate(_hijos(_hijo(nodo_imp, "Retenciones" + sufijo), "Retencion" + sufijo)):
        r = f"{ruta}/Retenciones{sufijo}/Retencion{sufijo}[{k + 1}]"
        base = _monto(t, "Base" + sufijo, r, avisos)
        tasa = _monto(t, "TasaOCuota" + sufijo, r, avisos)
        imp = _monto(t, "Importe" + sufijo, r, avisos)
        retenciones.append({"base": base[0], "impuesto": _attr(t, "Impuesto" + sufijo), "tipoFactor": _attr(t, "TipoFactor" + sufijo),
                            "tasaOCuota": tasa[0], "importe": imp[0], "_m": {"base": base[1], "tasa": tasa[1], "importe": imp[1]}})
    return {"traslados": traslados, "retenciones": retenciones}


def _completo(t: dict) -> dict:
    return {"base": t["base"], "impuesto": _clave_impuesto(t["impuesto"]), "tipoFactor": t["tipoFactor"], "tasaOCuota": t["tasaOCuota"], "importe": t["importe"]}


def _corto(t: dict) -> dict:
    return {"impuesto": _clave_impuesto(t["impuesto"]), "importe": t["importe"]}


_UUID = re.compile(r"^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$")
_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")
_TIPOS_VIEJOS = {"ingreso": "I", "egreso": "E", "traslado": "T"}


def _vacio() -> dict:
    return {
        "ok": False, "version": None, "tipoDeComprobante": None, "serie": None, "folio": None, "fecha": None,
        "formaPago": None, "metodoPago": None, "condicionesDePago": None, "moneda": None, "tipoCambio": None,
        "exportacion": None, "lugarExpedicion": None, "noCertificado": None, "subTotal": None, "descuento": None,
        "total": None, "informacionGlobal": None, "emisor": None, "receptor": None, "relacionados": [], "conceptos": [],
        "impuestos": None, "timbre": None, "pagos": None, "nomina": None, "impuestosLocales": None, "complementos": [],
        "addenda": False, "resumen": None, "avisos": [],
    }


def leer_cfdi(entrada: str | bytes) -> dict:
    """Lee un CFDI (texto o bytes) y devuelve sus datos. Nunca lanza: lo que no pudo leer lo anota en «avisos»."""
    r = _vacio()
    avisos = r["avisos"]
    try:
        _leer(entrada, r, avisos)
    except Exception as e:  # noqa: BLE001 — la promesa es no tronar nunca
        _aviso(avisos, "ERROR_INTERNO", f"No se pudo terminar de leer el XML ({e}); se devuelve lo leído hasta ahí.")
    return r


def _mayus(v: str | None) -> str | None:
    return (v or "").upper() or None


def _leer(entrada: Any, r: dict, avisos: list) -> None:
    texto = _decodificar(entrada, avisos)
    if not texto.strip():
        _aviso(avisos, "VACIO", "El archivo está vacío.")
        return
    doc = _parsear(texto, avisos)
    if not doc["hijos"]:
        _aviso(avisos, "NO_ES_XML", "No se encontró ningún elemento XML en el archivo.")
        return
    c = doc["hijos"][0]
    if c["nombre"] != "Comprobante":
        que = ("es un CFDI de retenciones e información de pagos, que tiene otra estructura" if c["nombre"] == "Retenciones"
               else "no es un CFDI de ingreso, egreso, traslado, nómina o pago")
        _aviso(avisos, "NO_ES_CFDI", f"La raíz del documento es <{c['qname']}>, no <Comprobante>: {que}.")
        return
    r["ok"] = True
    R = "Comprobante"
    r["version"] = _attr(c, "Version")
    if r["version"] not in ("4.0", "3.3"):
        v = r["version"] if r["version"] is not None else "sin versión"
        _aviso(avisos, "VERSION_NO_SOPORTADA", f"La versión del CFDI es «{v}»; esta biblioteca lee 4.0 y 3.3. Se leyó lo que coincide con esa estructura.", f"{R}/@Version")
    ns_esperado = NS_CFD3 if r["version"] == "3.3" else NS_CFD4 if r["version"] == "4.0" else None
    if ns_esperado and c["ns"] != ns_esperado:
        ns = c["ns"] if c["ns"] is not None else "ninguno"
        _aviso(avisos, "ESPACIO_DE_NOMBRES", f"El espacio de nombres del comprobante es «{ns}» y para la versión {r['version']} debería ser «{ns_esperado}».", R)

    tipo = _attr(c, "TipoDeComprobante")
    if tipo and tipo.lower() in _TIPOS_VIEJOS:
        tipo = _TIPOS_VIEJOS[tipo.lower()]
    r["tipoDeComprobante"] = tipo
    if not tipo:
        _aviso(avisos, "FALTA_DATO", "El comprobante no dice su tipo (TipoDeComprobante).", f"{R}/@TipoDeComprobante")
    elif tipo not in catalogos["tipoDeComprobante"]:
        _aviso(avisos, "CLAVE_DESCONOCIDA", f"El tipo de comprobante «{tipo}» no está en el catálogo (I, E, T, N, P).", f"{R}/@TipoDeComprobante")

    r["serie"] = _attr(c, "Serie")
    r["folio"] = _attr(c, "Folio")
    r["fecha"] = _attr(c, "Fecha")
    if not r["fecha"]:
        _aviso(avisos, "FALTA_DATO", "El comprobante no trae fecha.", f"{R}/@Fecha")
    elif not _FECHA.match(r["fecha"]):
        _aviso(avisos, "FECHA_INVALIDA", f"La fecha «{r['fecha']}» no tiene la forma AAAA-MM-DDThh:mm:ss.", f"{R}/@Fecha")
    r["formaPago"] = _attr(c, "FormaPago")
    r["metodoPago"] = _attr(c, "MetodoPago")
    r["condicionesDePago"] = _attr(c, "CondicionesDePago")
    r["moneda"] = _attr(c, "Moneda")
    r["tipoCambio"] = _n(c, "TipoCambio", R, avisos)
    r["exportacion"] = _attr(c, "Exportacion")
    r["lugarExpedicion"] = _attr(c, "LugarExpedicion")
    r["noCertificado"] = _attr(c, "NoCertificado")
    sub_total = _monto(c, "SubTotal", R, avisos)
    descuento = _monto(c, "Descuento", R, avisos)
    total = _monto(c, "Total", R, avisos)
    r["subTotal"], r["descuento"], r["total"] = sub_total[0], descuento[0], total[0]
    if r["subTotal"] is None:
        _aviso(avisos, "FALTA_DATO", "El comprobante no trae subtotal legible.", f"{R}/@SubTotal")
    if r["total"] is None:
        _aviso(avisos, "FALTA_DATO", "El comprobante no trae total legible.", f"{R}/@Total")

    ig = _hijo(c, "InformacionGlobal")
    if ig:
        r["informacionGlobal"] = {"periodicidad": _attr(ig, "Periodicidad"), "meses": _attr(ig, "Meses"), "anio": _attr(ig, "Año")}

    em = _hijo(c, "Emisor")
    if em:
        regimen = _attr(em, "RegimenFiscal")
        if regimen is None:
            regimen = _attr(_hijo(em, "RegimenFiscal"), "Regimen")
        r["emisor"] = {"rfc": _mayus(_attr(em, "Rfc")), "nombre": _attr(em, "Nombre"), "regimenFiscal": regimen,
                       "facAtrAdquirente": _attr(em, "FacAtrAdquirente")}
    else:
        _aviso(avisos, "FALTA_DATO", "El comprobante no trae emisor.", f"{R}/Emisor")
    re_ = _hijo(c, "Receptor")
    if re_:
        r["receptor"] = {
            "rfc": _mayus(_attr(re_, "Rfc")), "nombre": _attr(re_, "Nombre"), "usoCFDI": _attr(re_, "UsoCFDI"),
            "regimenFiscalReceptor": _attr(re_, "RegimenFiscalReceptor"), "domicilioFiscalReceptor": _attr(re_, "DomicilioFiscalReceptor"),
            "residenciaFiscal": _attr(re_, "ResidenciaFiscal"), "numRegIdTrib": _attr(re_, "NumRegIdTrib"),
        }
    else:
        _aviso(avisos, "FALTA_DATO", "El comprobante no trae receptor.", f"{R}/Receptor")

    for cr in _hijos(c, "CfdiRelacionados"):
        tr = _attr(cr, "TipoRelacion")
        for u in _hijos(cr, "CfdiRelacionado"):
            r["relacionados"].append({"tipoRelacion": tr, "uuid": _mayus(_attr(u, "UUID"))})

    conceptos_internos = []
    for idx, k in enumerate(_hijos(_hijo(c, "Conceptos"), "Concepto")):
        ruta = f"{R}/Conceptos/Concepto[{idx + 1}]"
        imp = _impuestos_de(_hijo(k, "Impuestos"), f"{ruta}/Impuestos", avisos, "")
        terceros = _hijo(k, "ACuentaTerceros")
        conceptos_internos.append(imp)
        r["conceptos"].append({
            "claveProdServ": _attr(k, "ClaveProdServ"),
            "noIdentificacion": _attr(k, "NoIdentificacion"),
            "cantidad": _n(k, "Cantidad", ruta, avisos),
            "claveUnidad": _attr(k, "ClaveUnidad"),
            "unidad": _attr(k, "Unidad"),
            "descripcion": _attr(k, "Descripcion"),
            "valorUnitario": _n(k, "ValorUnitario", ruta, avisos),
            "importe": _n(k, "Importe", ruta, avisos),
            "descuento": _n(k, "Descuento", ruta, avisos),
            "objetoImp": _attr(k, "ObjetoImp"),
            "traslados": [_completo(t) for t in imp["traslados"]],
            "retenciones": [_completo(t) for t in imp["retenciones"]],
            "cuentaPredial": [x for x in (_attr(p, "Numero") for p in _hijos(k, "CuentaPredial")) if x is not None],
            "informacionAduanera": [x for x in (_attr(a, "NumeroPedimento") for a in _hijos(k, "InformacionAduanera")) if x is not None],
            "aCuentaTerceros": {
                "rfc": _attr(terceros, "RfcACuentaTerceros"), "nombre": _attr(terceros, "NombreACuentaTerceros"),
                "regimenFiscal": _attr(terceros, "RegimenFiscalACuentaTerceros"), "domicilioFiscal": _attr(terceros, "DomicilioFiscalACuentaTerceros"),
            } if terceros else None,
        })
    if not r["conceptos"]:
        _aviso(avisos, "FALTA_DATO", "El comprobante no trae conceptos.", f"{R}/Conceptos")

    nodo_imp = _hijo(c, "Impuestos")
    imp_c = None
    if nodo_imp:
        imp_c = _impuestos_de(nodo_imp, f"{R}/Impuestos", avisos, "")
        imp_c["totalTrasladados"] = _monto(nodo_imp, "TotalImpuestosTrasladados", f"{R}/Impuestos", avisos)
        imp_c["totalRetenidos"] = _monto(nodo_imp, "TotalImpuestosRetenidos", f"{R}/Impuestos", avisos)

    tfd = pagos = locales = None
    nominas = []
    for comp in _hijos(c, "Complemento"):
        for h in comp["hijos"]:
            r["complementos"].append(h["nombre"])
            if h["nombre"] == "TimbreFiscalDigital" and tfd is None:
                tfd = h
            elif h["nombre"] == "Pagos" and pagos is None:
                pagos = h
            elif h["nombre"] == "Nomina":
                nominas.append(h)
            elif h["nombre"] == "ImpuestosLocales" and locales is None:
                locales = h
    r["addenda"] = len(_hijos(c, "Addenda")) > 0

    if tfd:
        uuid = (_attr(tfd, "UUID") or "").upper()
        r["timbre"] = {"version": _attr(tfd, "Version"), "uuid": uuid or None, "fechaTimbrado": _attr(tfd, "FechaTimbrado"),
                       "rfcProvCertif": _attr(tfd, "RfcProvCertif"), "noCertificadoSAT": _attr(tfd, "NoCertificadoSAT")}
        if not uuid:
            _aviso(avisos, "FALTA_DATO", "El timbre fiscal digital no trae UUID.", f"{R}/Complemento/TimbreFiscalDigital/@UUID")
        elif not _UUID.match(uuid):
            _aviso(avisos, "UUID_INVALIDO", f"El UUID «{uuid}» no tiene la forma de un folio fiscal (8-4-4-4-12 caracteres hexadecimales).", f"{R}/Complemento/TimbreFiscalDigital/@UUID")
    else:
        _aviso(avisos, "SIN_TIMBRE", "El XML no trae el timbre fiscal digital: no tiene folio fiscal (UUID). Puede ser un borrador o un comprobante sin timbrar.", f"{R}/Complemento")

    if pagos:
        r["pagos"] = _leer_pagos(pagos, f"{R}/Complemento/Pagos", avisos)
    isr_nomina = 0
    if nominas:
        r["nomina"], isr_nomina = _leer_nomina(nominas[0], f"{R}/Complemento/Nomina", avisos)
        if len(nominas) > 1:
            _aviso(avisos, "VARIAS_NOMINAS", f"El comprobante trae {len(nominas)} complementos de nómina; se leyó el primero.", f"{R}/Complemento")
    loc_tras = loc_ret = 0
    if locales:
        r["impuestosLocales"], loc_tras, loc_ret = _leer_locales(locales, f"{R}/Complemento/ImpuestosLocales", avisos)

    iva_por_tasa: dict[str, dict[str, int]] = {}
    iva = iva_exento_base = ieps = isr_ret = iva_ret = ieps_ret = tot_tras = tot_ret = 0
    hay_exento = False
    if imp_c:
        fuente_tras, fuente_ret = imp_c["traslados"], imp_c["retenciones"]
    else:
        fuente_tras = [t for x in conceptos_internos for t in x["traslados"]]
        fuente_ret = [t for x in conceptos_internos for t in x["retenciones"]]
        if fuente_tras or fuente_ret:
            _aviso(avisos, "IMPUESTOS_SIN_RESUMEN", "El comprobante no trae el nodo Impuestos con los totales; el resumen se sumó de los conceptos.", f"{R}/Impuestos")
    for t in fuente_tras:
        clave = _clave_impuesto(t["impuesto"])
        importe = t["_m"]["importe"] or 0
        if clave == "002":
            if (t["tipoFactor"] or "").lower() == "exento":
                hay_exento = True
                iva_exento_base += t["_m"]["base"] or 0
                continue
            tasa = _tasa_como_porcentaje(t["_m"]["tasa"])
            g = iva_por_tasa.setdefault(tasa, {"base": 0, "importe": 0})
            g["base"] += t["_m"]["base"] or 0
            g["importe"] += importe
            iva += importe
        elif clave == "003":
            ieps += importe
        tot_tras += importe
    for t in fuente_ret:
        clave = _clave_impuesto(t["impuesto"])
        importe = t["_m"]["importe"] or 0
        if clave == "001":
            isr_ret += importe
        elif clave == "002":
            iva_ret += importe
        elif clave == "003":
            ieps_ret += importe
        tot_ret += importe
    if imp_c:
        if imp_c["totalTrasladados"][1] is not None:
            tot_tras = imp_c["totalTrasladados"][1]
        if imp_c["totalRetenidos"][1] is not None:
            tot_ret = imp_c["totalRetenidos"][1]

    # Mismo orden de claves que un objeto de JavaScript: las que parecen enteros, de menor a mayor; luego las demás.
    def orden(k: str):
        return (0, int(k), "") if re.match(r"^(0|[1-9]\d*)$", k) else (1, 0, "")
    claves = sorted(iva_por_tasa.keys(), key=orden)
    r["resumen"] = {
        "ivaTrasladado": _de_millonesimas(iva),
        "ivaPorTasa": {k: {"base": _de_millonesimas(iva_por_tasa[k]["base"]), "importe": _de_millonesimas(iva_por_tasa[k]["importe"])} for k in claves},
        "ivaExentoBase": _de_millonesimas(iva_exento_base) if hay_exento else None,
        "iepsTrasladado": _de_millonesimas(ieps),
        "isrRetenido": _de_millonesimas(isr_ret + isr_nomina),
        "ivaRetenido": _de_millonesimas(iva_ret),
        "iepsRetenido": _de_millonesimas(ieps_ret),
        "impuestosLocalesTrasladados": _de_millonesimas(loc_tras),
        "impuestosLocalesRetenidos": _de_millonesimas(loc_ret),
        "totalTrasladados": _de_millonesimas(tot_tras),
        "totalRetenidos": _de_millonesimas(tot_ret),
    }

    if sub_total[1] is not None and total[1] is not None:
        esperado = sub_total[1] - (descuento[1] or 0) + tot_tras - tot_ret + loc_tras - loc_ret
        diferencia = abs(esperado - total[1])
        tolerancia = 10000 + 5000 * len(r["conceptos"])
        if diferencia > tolerancia:
            _aviso(avisos, "TOTAL_NO_CUADRA", f"El total dice {_fmt(total[0])} y la suma de subtotal, descuento e impuestos da {_fmt(_de_millonesimas(esperado))}.", f"{R}/@Total")

    if imp_c:
        r["impuestos"] = {
            "totalTrasladados": imp_c["totalTrasladados"][0],
            "totalRetenidos": imp_c["totalRetenidos"][0],
            "traslados": [_completo(t) for t in imp_c["traslados"]],
            "retenciones": [_corto(t) for t in imp_c["retenciones"]],
        }


def _leer_pagos(p: dict, R: str, avisos: list) -> dict:
    tot = _hijo(p, "Totales")
    res: dict = {"version": _attr(p, "Version"), "totales": None, "montoTotal": None, "pagos": []}
    if tot:
        campos = ["TotalRetencionesIVA", "TotalRetencionesISR", "TotalRetencionesIEPS", "TotalTrasladosBaseIVA16", "TotalTrasladosImpuestoIVA16",
                  "TotalTrasladosBaseIVA8", "TotalTrasladosImpuestoIVA8", "TotalTrasladosBaseIVA0", "TotalTrasladosImpuestoIVA0",
                  "TotalTrasladosBaseIVAExento", "MontoTotalPagos"]
        res["totales"] = {k[0].lower() + k[1:]: _n(tot, k, f"{R}/Totales", avisos) for k in campos}
    suma_mxn = 0
    sumable = True
    for i, pg in enumerate(_hijos(p, "Pago")):
        ruta = f"{R}/Pago[{i + 1}]"
        m = _monto(pg, "Monto", ruta, avisos)
        moneda_p = _attr(pg, "MonedaP")
        tc = _monto(pg, "TipoCambioP", ruta, avisos)
        if m[1] is None:
            sumable = False
        elif not moneda_p or moneda_p == "MXN":
            suma_mxn += m[1]
        elif tc[1] is not None:
            suma_mxn += _div_trunc(m[1] * tc[1], 1000000)
        else:
            sumable = False
        nodo_p = _hijo(pg, "ImpuestosP")
        imp_p = _impuestos_de(nodo_p or _hijo(pg, "Impuestos"), f"{ruta}/ImpuestosP", avisos, "P" if nodo_p else "")
        pago = {
            "fechaPago": _attr(pg, "FechaPago"), "formaDePagoP": _attr(pg, "FormaDePagoP"), "monedaP": moneda_p,
            "tipoCambioP": tc[0], "monto": m[0], "numOperacion": _attr(pg, "NumOperacion"),
            "rfcEmisorCtaOrd": _attr(pg, "RfcEmisorCtaOrd"), "rfcEmisorCtaBen": _attr(pg, "RfcEmisorCtaBen"),
            "traslados": [_completo(t) for t in imp_p["traslados"]],
            "retenciones": [_corto(t) for t in imp_p["retenciones"]],
            "documentos": [],
        }
        for j, d in enumerate(_hijos(pg, "DoctoRelacionado")):
            rd = f"{ruta}/DoctoRelacionado[{j + 1}]"
            ant = _monto(d, "ImpSaldoAnt", rd, avisos)
            pag = _monto(d, "ImpPagado", rd, avisos)
            ins = _monto(d, "ImpSaldoInsoluto", rd, avisos)
            if ant[1] is not None and pag[1] is not None and ins[1] is not None:
                dif = ant[1] - pag[1] - ins[1]
                if dif > 10000 or dif < -10000:
                    _aviso(avisos, "SALDO_NO_CUADRA", f"En el documento {j + 1} del pago {i + 1}, saldo anterior {_fmt(ant[0])} menos pagado {_fmt(pag[0])} no da el saldo insoluto {_fmt(ins[0])}.", rd)
            imp_dr = _impuestos_de(_hijo(d, "ImpuestosDR"), f"{rd}/ImpuestosDR", avisos, "DR")
            pago["documentos"].append({
                "idDocumento": _mayus(_attr(d, "IdDocumento")), "serie": _attr(d, "Serie"), "folio": _attr(d, "Folio"),
                "monedaDR": _attr(d, "MonedaDR"), "equivalenciaDR": _n(d, "EquivalenciaDR", rd, avisos),
                "tipoCambioDR": _n(d, "TipoCambioDR", rd, avisos), "metodoDePagoDR": _attr(d, "MetodoDePagoDR"),
                "numParcialidad": _entero(d, "NumParcialidad", rd, avisos),
                "impSaldoAnt": ant[0], "impPagado": pag[0], "impSaldoInsoluto": ins[0], "objetoImpDR": _attr(d, "ObjetoImpDR"),
                "traslados": [_completo(t) for t in imp_dr["traslados"]],
                "retenciones": [_completo(t) for t in imp_dr["retenciones"]],
            })
        res["pagos"].append(pago)
    if not res["pagos"]:
        _aviso(avisos, "FALTA_DATO", "El complemento de pagos no trae ningún pago.", R)
    if res["totales"] and res["totales"]["montoTotalPagos"] is not None:
        res["montoTotal"] = res["totales"]["montoTotalPagos"]
    elif sumable and res["pagos"]:
        res["montoTotal"] = _de_millonesimas(suma_mxn)
    return res


def _leer_nomina(nm: dict, R: str, avisos: list) -> tuple[dict, int]:
    em = _hijo(nm, "Emisor")
    re_ = _hijo(nm, "Receptor")
    per = _hijo(nm, "Percepciones")
    ded = _hijo(nm, "Deducciones")
    isr = 0
    hay_isr = False
    deducciones = []
    for i, d in enumerate(_hijos(ded, "Deduccion")):
        ruta = f"{R}/Deducciones/Deduccion[{i + 1}]"
        imp = _monto(d, "Importe", ruta, avisos)
        tipo = _attr(d, "TipoDeduccion")
        if tipo == "002" and imp[1] is not None:
            isr += imp[1]
            hay_isr = True
        deducciones.append({"tipoDeduccion": tipo, "clave": _attr(d, "Clave"), "concepto": _attr(d, "Concepto"), "importe": imp[0]})
    total_imp_ret = _monto(ded, "TotalImpuestosRetenidos", f"{R}/Deducciones", avisos) if ded else (None, None)
    if not hay_isr and total_imp_ret[1] is not None:
        isr = total_imp_ret[1]
    subsidio = 0
    otros = []
    for i, o in enumerate(_hijos(_hijo(nm, "OtrosPagos"), "OtroPago")):
        ruta = f"{R}/OtrosPagos/OtroPago[{i + 1}]"
        sub = _hijo(o, "SubsidioAlEmpleo")
        sc = _monto(sub, "SubsidioCausado", f"{ruta}/SubsidioAlEmpleo", avisos) if sub else (None, None)
        if sc[1] is not None:
            subsidio += sc[1]
        otros.append({"tipoOtroPago": _attr(o, "TipoOtroPago"), "clave": _attr(o, "Clave"), "concepto": _attr(o, "Concepto"),
                      "importe": _n(o, "Importe", ruta, avisos), "subsidioCausado": sc[0]})
    rr = f"{R}/Receptor"
    rp = f"{R}/Percepciones"
    nomina = {
        "version": _attr(nm, "Version"), "tipoNomina": _attr(nm, "TipoNomina"), "fechaPago": _attr(nm, "FechaPago"),
        "fechaInicialPago": _attr(nm, "FechaInicialPago"), "fechaFinalPago": _attr(nm, "FechaFinalPago"),
        "numDiasPagados": _n(nm, "NumDiasPagados", R, avisos), "totalPercepciones": _n(nm, "TotalPercepciones", R, avisos),
        "totalDeducciones": _n(nm, "TotalDeducciones", R, avisos), "totalOtrosPagos": _n(nm, "TotalOtrosPagos", R, avisos),
        "emisor": {"curp": _attr(em, "Curp"), "registroPatronal": _attr(em, "RegistroPatronal"), "rfcPatronOrigen": _attr(em, "RfcPatronOrigen")} if em else None,
        "receptor": {
            "curp": _attr(re_, "Curp"), "numSeguridadSocial": _attr(re_, "NumSeguridadSocial"),
            "fechaInicioRelLaboral": _attr(re_, "FechaInicioRelLaboral"), "antiguedad": _attr(re_, "Antigüedad"),
            "tipoContrato": _attr(re_, "TipoContrato"), "sindicalizado": _attr(re_, "Sindicalizado"), "tipoJornada": _attr(re_, "TipoJornada"),
            "tipoRegimen": _attr(re_, "TipoRegimen"), "numEmpleado": _attr(re_, "NumEmpleado"), "departamento": _attr(re_, "Departamento"),
            "puesto": _attr(re_, "Puesto"), "riesgoPuesto": _attr(re_, "RiesgoPuesto"), "periodicidadPago": _attr(re_, "PeriodicidadPago"),
            "banco": _attr(re_, "Banco"), "cuentaBancaria": _attr(re_, "CuentaBancaria"),
            "salarioBaseCotApor": _n(re_, "SalarioBaseCotApor", rr, avisos), "salarioDiarioIntegrado": _n(re_, "SalarioDiarioIntegrado", rr, avisos),
            "claveEntFed": _attr(re_, "ClaveEntFed"),
        } if re_ else None,
        "percepciones": {
            "totalSueldos": _n(per, "TotalSueldos", rp, avisos),
            "totalSeparacionIndemnizacion": _n(per, "TotalSeparacionIndemnizacion", rp, avisos),
            "totalJubilacionPensionRetiro": _n(per, "TotalJubilacionPensionRetiro", rp, avisos),
            "totalGravado": _n(per, "TotalGravado", rp, avisos),
            "totalExento": _n(per, "TotalExento", rp, avisos),
            "lista": [{"tipoPercepcion": _attr(p, "TipoPercepcion"), "clave": _attr(p, "Clave"), "concepto": _attr(p, "Concepto"),
                       "importeGravado": _n(p, "ImporteGravado", f"{rp}/Percepcion[{i + 1}]", avisos),
                       "importeExento": _n(p, "ImporteExento", f"{rp}/Percepcion[{i + 1}]", avisos)}
                      for i, p in enumerate(_hijos(per, "Percepcion"))],
        } if per else None,
        "deducciones": {
            "totalOtrasDeducciones": _n(ded, "TotalOtrasDeducciones", f"{R}/Deducciones", avisos),
            "totalImpuestosRetenidos": total_imp_ret[0],
            "lista": deducciones,
        } if ded else None,
        "otrosPagos": otros,
        "incapacidades": [{"diasIncapacidad": _entero(x, "DiasIncapacidad", f"{R}/Incapacidades/Incapacidad[{i + 1}]", avisos),
                           "tipoIncapacidad": _attr(x, "TipoIncapacidad"),
                           "importeMonetario": _n(x, "ImporteMonetario", f"{R}/Incapacidades/Incapacidad[{i + 1}]", avisos)}
                          for i, x in enumerate(_hijos(_hijo(nm, "Incapacidades"), "Incapacidad"))],
        "isrRetenido": _de_millonesimas(isr),
        "subsidioCausado": _de_millonesimas(subsidio),
    }
    return nomina, isr


def _leer_locales(l: dict, R: str, avisos: list) -> tuple[dict, int, int]:
    tras = ret = 0
    retenciones = []
    for i, x in enumerate(_hijos(l, "RetencionesLocales")):
        ruta = f"{R}/RetencionesLocales[{i + 1}]"
        imp = _monto(x, "Importe", ruta, avisos)
        if imp[1] is not None:
            ret += imp[1]
        retenciones.append({"impuesto": _attr(x, "ImpLocRetenido"), "tasa": _n(x, "TasadeRetencion", ruta, avisos), "importe": imp[0]})
    traslados = []
    for i, x in enumerate(_hijos(l, "TrasladosLocales")):
        ruta = f"{R}/TrasladosLocales[{i + 1}]"
        imp = _monto(x, "Importe", ruta, avisos)
        if imp[1] is not None:
            tras += imp[1]
        traslados.append({"impuesto": _attr(x, "ImpLocTrasladado"), "tasa": _n(x, "TasadeTraslado", ruta, avisos), "importe": imp[0]})
    tot_ret = _monto(l, "TotaldeRetenciones", R, avisos)
    tot_tras = _monto(l, "TotaldeTraslados", R, avisos)
    hay = bool(retenciones or traslados)
    res = {"version": _attr(l, "version"), "totalRetenciones": tot_ret[0], "totalTraslados": tot_tras[0], "retenciones": retenciones, "traslados": traslados}
    return res, (tras if hay else (tot_tras[1] or 0)), (ret if hay else (tot_ret[1] or 0))


# ---------------------------------------------------------------------------------------------------------------
# Una fila por comprobante
# ---------------------------------------------------------------------------------------------------------------

COLUMNAS = [
    "archivo", "version", "tipo", "fecha", "serie", "folio", "uuid", "emisor_rfc", "emisor_nombre", "receptor_rfc",
    "receptor_nombre", "uso_cfdi", "metodo_pago", "forma_pago", "moneda", "tipo_cambio", "subtotal", "descuento",
    "iva_trasladado", "ieps_trasladado", "isr_retenido", "iva_retenido", "locales_trasladados", "locales_retenidos",
    "total", "avisos",
]


def formato_numero(x: float | None) -> str:
    """Formato de número igual en Python y en JavaScript (1160 y no 1160.0)."""
    return _fmt(x)


def a_fila(r: dict, archivo: str = "") -> list[str]:
    """Convierte el resultado de leer_cfdi en una fila con las columnas de COLUMNAS (todo como texto)."""
    e = r.get("emisor") or {}
    rc = r.get("receptor") or {}
    s = r.get("resumen") or {}
    f = _fmt
    t = r.get("timbre") or {}
    return [
        archivo, r.get("version") or "", r.get("tipoDeComprobante") or "", r.get("fecha") or "", r.get("serie") or "", r.get("folio") or "",
        t.get("uuid") or "", e.get("rfc") or "", e.get("nombre") or "", rc.get("rfc") or "", rc.get("nombre") or "", rc.get("usoCFDI") or "",
        r.get("metodoPago") or "", r.get("formaPago") or "", r.get("moneda") or "", f(r.get("tipoCambio")), f(r.get("subTotal")), f(r.get("descuento")),
        f(s.get("ivaTrasladado")), f(s.get("iepsTrasladado")), f(s.get("isrRetenido")), f(s.get("ivaRetenido")),
        f(s.get("impuestosLocalesTrasladados")), f(s.get("impuestosLocalesRetenidos")), f(r.get("total")),
        "|".join(a["codigo"] for a in r["avisos"]),
    ]


def csv_linea(valores: list[str]) -> str:
    """Escapa una fila para CSV (RFC 4180)."""
    return ",".join(f'"{v.replace(chr(34), chr(34) * 2)}"' if re.search(r'[",\r\n]', v) else v for v in valores)
