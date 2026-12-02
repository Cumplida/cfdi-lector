// Página de demostración de cfdi-lector: lee el XML en el navegador y lo muestra. No envía nada.
import { leerCfdi, describir } from './lib/cfdi-lector.js';

const zona = document.getElementById('zona');
const archivo = document.getElementById('archivo');
const resultado = document.getElementById('resultado');
const pesos = new Intl.NumberFormat('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function el(etiqueta, props = {}, ...hijos) {
  const n = document.createElement(etiqueta);
  for (const [k, v] of Object.entries(props)) {
    if (k === 'clase') n.className = v;
    else n.setAttribute(k, v);
  }
  for (const h of hijos) if (h !== null && h !== undefined) n.append(h);
  return n;
}
const dinero = (x) => (x === null || x === undefined ? '' : pesos.format(x));

function tablaClaveValor(filas) {
  const t = el('table');
  for (const [k, v, numero] of filas) {
    if (v === null || v === undefined || v === '') continue;
    t.append(el('tr', {}, el('th', {}, k), el('td', numero ? { clase: 'n' } : {}, String(v))));
  }
  return t;
}

function tabla(encabezados, filas, numericas = []) {
  const t = el('table');
  t.append(el('tr', {}, ...encabezados.map((h, i) => el('th', numericas.includes(i) ? { clase: 'n' } : {}, h))));
  for (const f of filas) t.append(el('tr', {}, ...f.map((v, i) => el('td', numericas.includes(i) ? { clase: 'n' } : {}, v === null || v === undefined ? '' : String(v)))));
  return el('div', { clase: 'ancha' }, t);
}

function mostrar(r, nombre) {
  resultado.replaceChildren();
  const s = r.resumen || {};
  if (r.avisos.length) {
    resultado.append(el('h2', {}, 'Lo que no se pudo leer o conviene revisar'));
    const ul = el('ul', { clase: 'avisos' });
    for (const a of r.avisos) ul.append(el('li', {}, a.mensaje, a.ruta ? el('br') : null, a.ruta ? el('code', {}, a.ruta) : null));
    resultado.append(ul);
  } else {
    resultado.append(el('p', { clase: 'bien' }, `${nombre}: se leyó completo, sin avisos. El sello no se validó.`));
  }
  if (!r.ok) return;
  resultado.append(el('h2', {}, 'Comprobante'));
  resultado.append(tablaClaveValor([
    ['Tipo', describir('tipoDeComprobante', r.tipoDeComprobante)],
    ['Versión', r.version],
    ['Fecha', r.fecha],
    ['Serie y folio', [r.serie, r.folio].filter(Boolean).join(' ')],
    ['Folio fiscal (UUID)', r.timbre && r.timbre.uuid],
    ['Emisor', r.emisor && `${r.emisor.rfc || ''} ${r.emisor.nombre || ''}`.trim()],
    ['Régimen del emisor', r.emisor && describir('regimenFiscal', r.emisor.regimenFiscal)],
    ['Receptor', r.receptor && `${r.receptor.rfc || ''} ${r.receptor.nombre || ''}`.trim()],
    ['Uso del CFDI', r.receptor && describir('usoCFDI', r.receptor.usoCFDI)],
    ['Método de pago', describir('metodoPago', r.metodoPago)],
    ['Forma de pago', describir('formaPago', r.formaPago)],
    ['Moneda', r.moneda + (r.tipoCambio ? ` (tipo de cambio ${r.tipoCambio})` : '')],
    ['Subtotal', dinero(r.subTotal), true],
    ['Descuento', r.descuento ? dinero(r.descuento) : '', true],
    ['IVA trasladado', s.ivaTrasladado ? dinero(s.ivaTrasladado) : '', true],
    ['IEPS trasladado', s.iepsTrasladado ? dinero(s.iepsTrasladado) : '', true],
    ['ISR retenido', s.isrRetenido ? dinero(s.isrRetenido) : '', true],
    ['IVA retenido', s.ivaRetenido ? dinero(s.ivaRetenido) : '', true],
    ['Impuestos locales trasladados', s.impuestosLocalesTrasladados ? dinero(s.impuestosLocalesTrasladados) : '', true],
    ['Impuestos locales retenidos', s.impuestosLocalesRetenidos ? dinero(s.impuestosLocalesRetenidos) : '', true],
    ['Total', dinero(r.total), true],
    ['CFDI relacionados', r.relacionados.map((x) => `${describir('tipoRelacion', x.tipoRelacion)}: ${x.uuid}`).join('; ')],
    ['Complementos', r.complementos.join(', ')],
  ]));
  if (r.conceptos.length) {
    resultado.append(el('h2', {}, `Conceptos (${r.conceptos.length})`));
    resultado.append(tabla(['Clave', 'Descripción', 'Cantidad', 'Importe', 'IVA', 'Retenciones'], r.conceptos.map((k) => [
      k.claveProdServ, k.descripcion, k.cantidad, dinero(k.importe),
      dinero(k.traslados.filter((t) => t.impuesto === '002').reduce((a, t) => a + (t.importe || 0), 0)),
      dinero(k.retenciones.reduce((a, t) => a + (t.importe || 0), 0)),
    ]), [2, 3, 4, 5]));
  }
  if (r.pagos) {
    resultado.append(el('h2', {}, `Pagos ${r.pagos.version || ''}`));
    const filas = [];
    for (const p of r.pagos.pagos) for (const d of p.documentos) filas.push([p.fechaPago, d.idDocumento, d.numParcialidad, dinero(d.impSaldoAnt), dinero(d.impPagado), dinero(d.impSaldoInsoluto)]);
    resultado.append(tabla(['Fecha de pago', 'Factura que paga', 'Parcialidad', 'Saldo anterior', 'Pagado', 'Saldo insoluto'], filas, [2, 3, 4, 5]));
  }
  if (r.nomina) {
    const nm = r.nomina;
    resultado.append(el('h2', {}, 'Nómina'));
    resultado.append(tablaClaveValor([
      ['Periodo', `${nm.fechaInicialPago} a ${nm.fechaFinalPago} (${nm.numDiasPagados} días)`],
      ['Fecha de pago', nm.fechaPago],
      ['Total de percepciones', dinero(nm.totalPercepciones), true],
      ['Gravado / exento', nm.percepciones ? `${dinero(nm.percepciones.totalGravado)} / ${dinero(nm.percepciones.totalExento)}` : '', true],
      ['Total de deducciones', dinero(nm.totalDeducciones), true],
      ['ISR retenido', dinero(nm.isrRetenido), true],
      ['Subsidio causado', dinero(nm.subsidioCausado), true],
    ]));
  }
  const json = JSON.stringify(r, null, 2);
  const copiar = el('button', { type: 'button', clase: 'boton' }, 'Copiar JSON');
  copiar.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(json); copiar.textContent = 'Copiado'; } catch { copiar.textContent = 'No se pudo copiar'; }
  });
  resultado.append(el('details', {}, el('summary', {}, 'Todo lo leído, como JSON'), el('p', {}, copiar), el('pre', {}, json)));
}

async function abrir(file) {
  if (!file) return;
  mostrar(leerCfdi(await file.arrayBuffer()), file.name);
}

archivo.addEventListener('change', () => abrir(archivo.files[0]));
zona.addEventListener('dragover', (e) => { e.preventDefault(); zona.classList.add('encima'); });
zona.addEventListener('dragleave', () => zona.classList.remove('encima'));
zona.addEventListener('drop', (e) => { e.preventDefault(); zona.classList.remove('encima'); abrir(e.dataTransfer.files[0]); });
for (const b of document.querySelectorAll('[data-ej]')) {
  b.addEventListener('click', async () => {
    const r = await fetch(`ejemplos/${b.dataset.ej}`);
    mostrar(leerCfdi(await r.arrayBuffer()), b.dataset.ej);
  });
}
