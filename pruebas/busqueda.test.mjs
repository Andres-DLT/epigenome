// Ejecutar desde la raíz con: node --test "pruebas/*.test.mjs"
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {preparar, buscar, normalizar} from '../busqueda.js';

const leer = f => readFileSync(new URL(f, import.meta.url), 'utf8');
const indice = preparar(JSON.parse(leer('../indice.json')));
const ver = q => buscar(indice, q);
const ids = q => ver(q).filas.map(r => r.id).sort();
const PAGINA = 12;

test('responde a todos los términos en español que entiende el motor local', () => {
  const motor = leer('../EpiGenome/fase15/motor15.py');
  const claves = n => Object.keys(JSON.parse(motor.match(new RegExp('^' + n + '=(\\{.*\\})$', 'm'))[1].replaceAll("'", '"')));
  const terminos = new Set(['ES', 'SITES', 'WORDS'].flatMap(claves));
  assert.ok(terminos.size >= 60);
  assert.deepEqual([...terminos].filter(t => !ver(t).filas.length), []);
});

test('el español y el inglés dan los mismos artículos', () => {
  for (const [es, en] of [['hígado', 'liver'], ['riñón', 'kidney'], ['ovario', 'ovarian'], ['mama', 'breast'], ['envejecimiento', 'aging'], ['esquizofrenia', 'schizophrenia'], ['temozolomida', 'temozolomide'], ['cisplatino', 'cisplatin'], ['endometriosis', 'endometriosis'], ['hipoxia', 'hypoxia']])
    assert.deepEqual(ids(es), ids(en), es + ' / ' + en);
});

test('no confunde palabras que solo comparten letras', () => {
  const titulos = q => ver(q).filas.map(r => ' ' + normalizar(r.t).replace(/[^a-z0-9]+/g, ' ') + ' ');
  assert.ok(titulos('met').length && titulos('met').every(t => t.includes(' met ')));
  assert.ok(titulos('color').every(t => /\bcolou?r/.test(t) && !t.includes(' colorectal ')));
  assert.ok(ver('seno').filas.every(r => r.s.includes('Mama')));
  assert.ok(titulos('heces').every(t => !t.includes(' echoes ')));
});

test('conserva lo que ya encontraban los ejemplos de la página', () => {
  const antes = {'SFRP1 cáncer edad': 5, 'TMEFF2 próstata': 2, 'BRCA1 mama': 56};
  for (const [q, n] of Object.entries(antes)) assert.ok(ver(q).filas.length >= n && !ver(q).parcial, q);
  assert.ok(ver('TP53').filas.length > 128, 'p53 cuenta como TP53');
  assert.deepEqual(ids('p53'), ids('TP53'));
  assert.deepEqual(ids('sfrp-1'), ids('SFRP1'));
});

test('entiende preguntas completas', () => {
  for (const q of ['¿Cómo afecta el ejercicio al envejecimiento?', '¿Qué genes se relacionan con cáncer de próstata?', '¿El tabaquismo acelera la edad epigenética?'])
    assert.ok(ver(q).filas.length > 5 && !ver(q).sinCoincidencia.length, q);
});

test('avisa en lugar de ocultar lo que no encuentra', () => {
  const r = ver('pepinillo cáncer');
  assert.deepEqual(r.sinCoincidencia, ['pepinillo']);
  assert.ok(r.filas.length > 1000);
  assert.equal(ver('pepinillo').filas.length, 0);
  assert.equal(ver('diazepam leucemia próstata').parcial, true);
});

test('PMID, sonda, año, revista y filtros son exactos', () => {
  assert.deepEqual(ids('30669119'), ['30669119']);
  assert.ok(ver('cg05575921').filas.length && ver('cg05575921').filas.every(r => r.cpg.includes('cg05575921')));
  assert.ok(ver('mama 2024').filas.every(r => r.y === '2024' && r.s.includes('Mama')));
  assert.ok(ver('Clinical epigenetics').filas.every(r => r.j === 'Clinical epigenetics'));
  assert.ok(buscar(indice, 'mama', r => r.rev).filas.every(r => r.rev));
  assert.equal(ver('').filas.length, 10000);
});

test('ordena por relevancia y no solo por fecha', () => {
  const primero = ver('edad').filas[0];
  assert.ok(primero.a.includes('A'), primero.t);
  assert.ok(ver('SFRP1 cáncer de colon').filas[0].gt.includes('SFRP1'));
});

test('los suplementos de congreso no encabezan el listado y siguen localizables', () => {
  const suplementos = ['43209890', '43215852'], enOrden = q => ver(q).filas.map(r => r.id), todos = enOrden('');
  assert.equal(todos.length, 10000);
  assert.deepEqual(todos.slice(-2).sort(), suplementos);
  for (const id of suplementos) assert.deepEqual(ids(id), [id]);
  assert.ok(enOrden('abstract supplement').slice(0, PAGINA).includes('43215852'));
});

test('el artículo esperado aparece en la primera página', t => {
  const {consultas} = JSON.parse(leer('consultas.json'));
  let aciertos = 0, vacias = 0;
  const inicio = performance.now();
  for (const {q, pmid} of consultas) {
    const {filas} = ver(q);
    if (!filas.length) vacias++;
    if (filas.slice(0, PAGINA).some(r => r.id === pmid)) aciertos++;
  }
  const ms = (performance.now() - inicio) / consultas.length;
  t.diagnostic(`${aciertos} de ${consultas.length} en la primera página, ${vacias} sin resultados, ${ms.toFixed(1)} ms por consulta`);
  assert.ok(aciertos >= .85 * consultas.length, 'bajó la calidad de la búsqueda');
  assert.ok(vacias <= 3);
});
