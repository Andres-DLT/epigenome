import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const lee = f => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8').replace(/^\ufeff/, '');
const csv = texto => {
  const filas = [[]]; let campo = '', dentro = false;
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i];
    if (dentro) { if (c !== '"') campo += c; else if (texto[i + 1] === '"') { campo += c; i++; } else dentro = false; }
    else if (c === '"') dentro = true;
    else if (c === ';') { filas.at(-1).push(campo); campo = ''; }
    else if (c === '\n') { filas.at(-1).push(campo); campo = ''; filas.push([]); }
    else if (c !== '\r') campo += c;
  }
  const [cabecera, ...resto] = filas.filter(f => f.length);
  return resto.map(f => { assert.equal(f.length, cabecera.length); return Object.fromEntries(cabecera.map((k, i) => [k, f[i]])); });
};
const cohortes = csv(lee('cohortes.csv'));

test('las cohortes cubren cada título del catálogo con SFRP1 o TMEFF2', () => {
  const esperados = csv(lee('catalogo.csv')).filter(r => /\b(SFRP1|TMEFF2)\b/i.test(r['Título'])).map(r => r.PMID).sort();
  assert.equal(esperados.length, 60);
  assert.deepEqual(cohortes.map(r => r.PMID).sort(), esperados);
});

test('cada PMID tiene decisión humana y los totales coinciden con el informe', () => {
  const n = {};
  for (const r of cohortes) { const k = r['Decisión humana'].split(',')[0]; n[k] = (n[k] ?? 0) + 1; }
  assert.deepEqual(n, { Incluir: 28, Excluir: 25, 'No cohorte': 5, 'No evaluable': 2 });
});

test('los porcentajes del informe salen de sus recuentos', () => {
  const filas = [...lee('cohortes.md').matchAll(/^\| \d{8} \| .+? \| (\d+)\/(\d+) \| ([\d,]+) \(/gm)];
  assert.equal(filas.length, 29);
  for (const [, k, t, p] of filas) assert.ok(Math.abs(100 * k / t - Number(p.replace(',', '.'))) <= 0.051, `${k}/${t}`);
});
