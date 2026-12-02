// Corre la batería compartida casos.json (la misma que corre Python) y prueba la línea de comandos.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { leerCfdi, aFila, COLUMNAS, describir } from '../src/index.js';

const raiz = new URL('../../', import.meta.url);
const { casos } = JSON.parse(readFileSync(new URL('casos.json', raiz), 'utf8'));

function valorEn(obj, ruta) {
  let actual = obj;
  for (const parte of ruta.split('.')) {
    if (actual === null || actual === undefined) return undefined;
    if (parte === 'length' && (Array.isArray(actual) || typeof actual === 'string')) actual = actual.length;
    else if (Array.isArray(actual)) actual = actual[Number(parte)];
    else actual = actual[parte];
  }
  return actual;
}

for (const caso of casos) {
  test(caso.nombre, () => {
    const entrada = caso.archivo ? readFileSync(new URL(caso.archivo, raiz)) : caso.texto;
    const r = leerCfdi(entrada);
    JSON.stringify(r); // siempre se puede pasar a JSON
    for (const [ruta, esperado] of Object.entries(caso.espera || {})) {
      const valor = valorEn(r, ruta);
      if (typeof esperado === 'number' && typeof valor === 'number') {
        assert.ok(Math.abs(valor - esperado) < 1e-9, `${ruta}: se esperaba ${esperado} y salió ${valor}`);
      } else {
        assert.deepEqual(valor, esperado, `${ruta}: se esperaba ${JSON.stringify(esperado)} y salió ${JSON.stringify(valor)}`);
      }
    }
    const codigos = r.avisos.map((a) => a.codigo);
    for (const c of caso.avisos || []) assert.ok(codigos.includes(c), `falta el aviso ${c}; salieron: ${codigos.join(', ')}`);
    if (caso.sinAvisos) assert.deepEqual(codigos, [], `no debía haber avisos: ${codigos.join(', ')}`);
  });
}

test('El lector propio y una entrada como texto dan lo mismo que los bytes', () => {
  const bytes = readFileSync(new URL('ejemplos/pago-40.xml', raiz));
  const a = leerCfdi(bytes);
  const b = leerCfdi(bytes.toString('utf8'), { lector: 'propio' });
  assert.deepEqual(a, b);
});

test('Nunca lanza, ni con entradas absurdas', () => {
  for (const x of [null, undefined, 42, {}, '<', '<<<>>>', '<a b="', '<?xml', '<!DOCTYPE', '&amp;', '<a><b></a>', '\u0000']) {
    const r = leerCfdi(x);
    assert.equal(typeof r.ok, 'boolean');
    assert.ok(Array.isArray(r.avisos));
  }
  const profundo = '<a>'.repeat(20000) + '</a>'.repeat(20000);
  assert.equal(leerCfdi(profundo).ok, false);
});

test('aFila y describir', () => {
  const r = leerCfdi(readFileSync(new URL('ejemplos/ingreso-40.xml', raiz)));
  const fila = aFila(r, 'ingreso-40.xml');
  assert.equal(fila.length, COLUMNAS.length);
  assert.equal(fila[COLUMNAS.indexOf('total')], '11590');
  assert.equal(fila[COLUMNAS.indexOf('iva_trasladado')], '1520');
  assert.equal(describir('usoCFDI', 'G03'), 'G03 Gastos en general');
  assert.equal(describir('formaPago', 'ZZ'), 'ZZ');
});

test('Línea de comandos: --csv y --json', () => {
  const cli = fileURLToPath(new URL('../bin/cli.js', import.meta.url));
  const ejemplos = fileURLToPath(new URL('ejemplos/', raiz));
  const salida = execFileSync(process.execPath, [cli, ejemplos, '--csv'], { encoding: 'utf8' });
  const lineas = salida.trim().split('\n');
  assert.equal(lineas[0], COLUMNAS.join(','));
  assert.equal(lineas.length, 10);
  const json = JSON.parse(execFileSync(process.execPath, [cli, ejemplos + 'nomina-40.xml', '--json'], { encoding: 'utf8' }));
  assert.equal(json.nomina.isrRetenido, 650);
  assert.equal(json.archivo, 'nomina-40.xml');
});
