#!/usr/bin/env node
// Línea de comandos de cfdi-lector. Uso: cfdi-lector factura.xml [más.xml | carpeta ...] [--json | --csv]
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join, basename } from 'node:path';
import { leerCfdi, aFila, csv, COLUMNAS, VERSION } from '../src/index.js';

const AYUDA = `cfdi-lector ${VERSION}: lee CFDI 4.0 y 3.3 y los entrega como datos.

Uso:
  cfdi-lector factura.xml               JSON del comprobante
  cfdi-lector *.xml --csv > cfdi.csv    una fila por comprobante
  cfdi-lector carpeta/ --json           todos los .xml de la carpeta (sin subcarpetas)

Opciones:
  --json     JSON (por omisión). Con varios archivos, una lista.
  --csv      CSV con encabezados, una fila por comprobante.
  --ayuda    esta ayuda.

Sale con 0 si todos se leyeron como CFDI, 1 si alguno no, y 2 si faltan archivos.
No valida el sello ni consulta al SAT: lee lo que el XML dice.`;

const args = process.argv.slice(2);
if (args.includes('--ayuda') || args.includes('--help') || args.includes('-h')) {
  console.log(AYUDA);
  process.exit(0);
}
if (args.includes('--version')) {
  console.log(VERSION);
  process.exit(0);
}
const formato = args.includes('--csv') ? 'csv' : 'json';
const rutas = [];
for (const a of args.filter((x) => !x.startsWith('--'))) {
  let st;
  try {
    st = statSync(a);
  } catch {
    console.error(`No existe: ${a}`);
    process.exit(2);
  }
  if (st.isDirectory()) {
    for (const f of readdirSync(a).sort()) if (f.toLowerCase().endsWith('.xml')) rutas.push(join(a, f));
  } else rutas.push(a);
}
if (!rutas.length) {
  console.error(AYUDA);
  process.exit(2);
}
const resultados = rutas.map((ruta) => ({ archivo: basename(ruta), r: leerCfdi(readFileSync(ruta)) }));
if (formato === 'csv') {
  const lineas = [csv(COLUMNAS)];
  for (const { archivo, r } of resultados) lineas.push(csv(aFila(r, archivo)));
  process.stdout.write(lineas.join('\n') + '\n');
} else {
  const salida = resultados.length === 1 ? { archivo: resultados[0].archivo, ...resultados[0].r } : resultados.map(({ archivo, r }) => ({ archivo, ...r }));
  process.stdout.write(JSON.stringify(salida, null, 2) + '\n');
}
process.exit(resultados.every(({ r }) => r.ok) ? 0 : 1);
