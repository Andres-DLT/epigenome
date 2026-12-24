// Búsqueda bibliográfica en español e inglés sobre indice.json. Sin red, dependencias ni modelos.
// Cada palabra se interpreta como área, tejido, gen, PMID, sonda, año o texto del título.

export const normalizar = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const trocear = s => normalizar(s)
  .replace(/([a-z])-(?=\d)/g, '$1')
  .replace(/\b(?:type|tipo) (\d|i{1,3})\b/g, 'type$1')
  .match(/[a-z0-9]+/g) || [];
const lista = s => s.split(' ');
const mapa = grupos => new Map(grupos.flatMap(([palabras, valor]) => lista(palabras).map(p => [p, valor])));

const AREAS = mapa([
  ['cancer canceres oncologia oncologico oncologica oncology tumor tumores tumors tumoral tumorales carcinoma carcinomas neoplasia neoplasias', 'C'],
  ['edad edades envejecimiento envejecer envejecido envejecidos longevidad vejez age aging ageing', 'A'],
  ['neurociencia neurociencias neurologia neurologico neurologicos neurologica neurologicas', 'N'],
  ['metabolismo metabolico metabolica metabolicos metabolicas metabolism metabolic', 'M'],
  ['ambiente ambiental ambientales medioambiente medioambiental medioambientales environment environmental', 'E']
]);

const TEJIDOS = mapa([
  ['mama mamas mamario mamaria mamarios mamarias seno senos breast mammary', 'Mama'],
  ['prostata prostatico prostatica prostate prostatic', 'Próstata'],
  ['vejiga urotelial bladder urothelial', 'Vejiga'],
  ['pancreas pancreatico pancreatica pancreatic', 'Páncreas'],
  ['colon colorrectal recto rectal colorectal', 'Colon y recto'],
  ['rinon rinones renal renales kidney', 'Riñón'],
  ['pulmon pulmones pulmonar pulmonares lung', 'Pulmón'],
  ['cerebro cerebral cerebrales brain', 'Cerebro'],
  ['sangre sanguineo sanguinea blood', 'Sangre'],
  ['higado hepatico hepatica hepaticos hepaticas liver hepatic', 'Hígado'],
  ['ovario ovarios ovarico ovarica ovarian ovary', 'Ovario']
]);

// Nombres alternativos que las etiquetas del índice no recogen. Se buscan en el título.
const GENES = {TP53: ['tp53', 'p53'], CDKN2A: ['cdkn2a', 'p16', 'p16ink4a'], SFRP1: ['sfrp1'], TMEFF2: ['tmeff2']};
const ALIAS = new Map(Object.entries(GENES).flatMap(([g, xs]) => xs.map(x => [x, g])));

const FRASES = [
  ['cabeza y cuello', {tejido: 'Cabeza y cuello'}],
  ['estilo de vida', ['lifestyle']], ['estilos de vida', ['lifestyle']], ['vida temprana', ['early life']], ['inicio temprano', ['early onset']], ['largo plazo', ['long term']],
  ['medula osea', ['bone marrow']], ['medula espinal', ['spinal cord']], ['sistema nervioso', ['nervous system', 'neural']], ['metales pesados', ['heavy metal', 'cadmium', 'arsenic']],
  ['redes neuronales', ['neural network', 'deep learning']], ['te verde', ['green tea', 'egcg', 'epigallocatechin']], ['deficit de atencion', ['attention deficit', 'adhd']],
  ['actividad fisica', ['physical activity', 'exercise']],
  ['aprendizaje automatico', ['machine learning']], ['aprendizaje profundo', ['deep learning']],
  ['inteligencia artificial', ['artificial intelligence', 'machine learning', 'deep learning']],
  ['adn tumoral circulante', ['ctdna', 'circulating tumor', 'cell free']],
  ['adn circulante', ['cfdna', 'ctdna', 'cell free', 'circulating']], ['adn libre', ['cfdna', 'cell free']],
  ['biopsia liquida', ['liquid biops', 'cfdna', 'ctdna', 'cell free']],
  ['recien nacidos', ['newborn', 'neonat']], ['recien nacido', ['newborn', 'neonat']],
  ['acido folico', ['folic acid', 'folate']],
  ['restriccion calorica', ['caloric restriction', 'calorie restriction', 'dietary restriction']],
  ['cuello del utero', ['cervical', 'cervix']], ['cuello uterino', ['cervical', 'cervix']],
  ['celulas no pequenas', ['non small cell', 'nsclc']], ['celulas pequenas', ['small cell', 'sclc']], ['celulas claras', ['clear cell', 'ccrcc']], ['celulas escamosas', ['squamous']],
  ['no microcitico', ['non small cell', 'nsclc']],
  ['triple negativo', ['triple negative', 'tnbc']], ['celulas madre', ['stem cell']],
  ['sistema inmunitario', ['immun']], ['sistema inmune', ['immun']],
  ['presion arterial', ['blood pressure', 'hypertens']],
  ['accidente cerebrovascular', ['stroke']], ['derrame cerebral', ['stroke']],
  ['higado graso', ['fatty liver', 'nafld', 'masld', 'steato']],
  ['indice de masa corporal', ['body mass index', 'bmi']], ['masa corporal', ['body mass', 'bmi']],
  ['estres postraumatico', ['posttraumatic stress', 'post traumatic', 'ptsd']],
  ['ensayos clinicos', ['trial', 'randomi']], ['ensayo clinico', ['trial', 'randomi']],
  ['revision sistematica', ['systematic review', 'meta analysis']],
  ['aleatorizacion mendeliana', ['mendelian randomi']],
  ['sindrome de down', ['down syndrome', 'trisomy 21']], ['celula unica', ['single cell']], ['esperanza de vida', ['lifespan', 'life expectancy']]
];

// Términos sin parecido suficiente con el inglés. El resto se resuelve por raíz común.
const VOCABULARIO = mapa([
  // Epigenética y laboratorio
  ['reloj relojes', ['clock']], ['adn', ['dna']], ['arn', ['rna']], ['microarn microarns', ['microrna', 'mirna']],
  ['marcador marcadores biomarcador biomarcadores', ['marker', 'biomarker']], ['expresion', ['expression']],
  ['senescencia senescente senescentes', ['senescen']], ['desmetilacion', ['demethylat']],
  ['celula celulas celular celulares', ['cell']], ['tejido tejidos', ['tissue']], ['ensayo ensayos', ['trial', 'assay']],
  // Salud y evolución clínica
  ['riesgo riesgos', ['risk']], ['supervivencia sobrevida sobrevivientes supervivientes', ['surviv']],
  ['pronostico pronosticos', ['prognos']], ['diagnostico diagnosticos diagnosticar', ['diagnos']],
  ['tratamiento tratamientos terapia terapias', ['treatment', 'therap']], ['quimioterapia', ['chemotherap']],
  ['farmaco farmacos medicamento medicamentos', ['drug']], ['resistencia resistente resistentes', ['resistan']],
  ['recaida recaidas recurrencia', ['relapse', 'recurren']], ['muerte muertes', ['death', 'mortality']],
  ['respuesta respuestas', ['respon']], ['deterioro', ['decline', 'impairment']], ['enfermedad enfermedades', ['disease', 'disorder']], ['salud', ['health']],
  ['sano sana sanos sanas saludable saludables', ['healthy']], ['dolor', ['pain']],
  ['agudo aguda agudos agudas', ['acute']], ['prueba pruebas', ['test', 'assay']], ['cirugia quirurgico quirurgica', ['surg']], ['trasplante trasplantes', ['transplant']],
  ['vacuna vacunas vacunacion', ['vaccin']], ['herencia hereditario hereditaria heredado', ['inherit', 'heredit']], ['inhalado inhalada inhalacion', ['inhal']],
  ['herida heridas', ['wound']], ['lesion lesiones', ['lesion', 'injury']],
  ['deteccion detectar', ['detect']], ['prevencion prevenir', ['prevent']], ['prediccion predecir predictor predictores', ['predict']],
  // Enfermedades
  ['leucemia leucemias', ['leukemi', 'leukaemi']], ['linfoma linfomas', ['lymphoma']], ['asma', ['asthma']],
  ['esquizofrenia', ['schizophren']], ['autismo autista', ['autis']], ['depresion depresivo depresiva depresivos depresivas', ['depress']],
  ['ansiedad', ['anxiety']], ['estres', ['stress']], ['demencia', ['dementia']], ['vih', ['hiv']],
  ['corazon cardiaco cardiaca cardiacos cardiacas', ['heart', 'cardiac', 'cardio']], ['infarto', ['infarction', 'ami']], ['ictus', ['stroke']],
  ['colesterol', ['cholesterol']], ['fragilidad', ['frailty', 'frail']], ['preeclampsia', ['preeclamp', 'pre eclamp']],
  ['inflamacion inflamatorio inflamatoria inflamatorios inflamatorias', ['inflamm']], ['obesidad obeso obesa obesos', ['obes', 'adipos']],
  ['diabetes diabetico diabetica diabeticos', ['diabet']], ['cervicouterino cervicouterina', ['cervical', 'cervix']],
  ['epoc', ['copd', 'chronic obstructive']], ['ela', ['als', 'amyotrophic']], ['tdah', ['adhd', 'attention deficit']], ['tept', ['ptsd', 'posttraumatic stress']], ['acv', ['stroke']],
  ['imc', ['bmi', 'body mass index']], ['vph', ['hpv', 'papillomavirus']], ['vhb', ['hbv', 'hepatitis b']], ['vhc', ['hcv', 'hepatitis c']], ['sida', ['aids', 'hiv']], ['lma', ['aml', 'acute myeloid leukemia']],
  ['llc', ['cll', 'chronic lymphocytic leukemia']], ['migrana', ['migraine']], ['catarata cataratas', ['cataract']], ['sordera', ['hearing loss', 'deaf']], ['ceguera', ['blind']],
  ['escamoso escamosa escamosos escamosas epidermoide', ['squamous']], ['plasma', ['plasma']], ['suero', ['serum']], ['etapa etapas estadio estadios', ['stage']],
  ['microcitico', ['small cell']], ['metastasis metastasico metastasica', ['metasta']],
  // Exposiciones y hábitos
  ['tabaquismo tabaco fumar fumador fumadora fumadores fumadoras cigarro cigarros cigarrillo cigarrillos', ['smok', 'tobacco', 'cigarette']],
  ['ejercicio ejercicios entrenamiento deporte', ['exercise', 'physical activity', 'training']],
  ['dieta dietas alimentacion alimentario alimentaria', ['diet', 'nutrition', 'food']], ['contaminacion contaminante contaminantes', ['pollut']],
  ['sueno dormir', ['sleep']], ['insomnio', ['insomnia']], ['ayuno', ['fasting']], ['habito habitos', ['habit', 'lifestyle', 'behavior', 'behaviour']],
  ['ultravioleta', ['ultraviolet', 'uv', 'uva', 'uvb', 'sun']], ['agua aguas', ['water', 'groundwater']], ['aire', ['air']], ['clima climatico climatica', ['climat']], ['trabajo laboral ocupacional', ['occupation', 'work']],
  ['soledad', ['loneliness', 'social isolation']], ['ingresos', ['income']], ['vecindario barrio', ['neighborhood', 'neighbourhood']], ['racismo racial', ['racis', 'racial']], ['guerra', ['war', 'veteran', 'military']], ['desastre', ['disaster']],
  ['plaguicida plaguicidas pesticida pesticidas', ['pesticid']], ['pobreza', ['poverty', 'socioeconomic']],
  ['maltrato abuso', ['maltreatment', 'abuse', 'adversity']], ['calor', ['heat']], ['vino', ['wine']], ['cafe', ['coffee']], ['leche', ['milk']], ['lactancia', ['breastfe', 'breastmilk', 'lactation']], ['marihuana', ['cannabis', 'marijuana']], ['soya soja', ['soy', 'soybean', 'genistein']], ['peso', ['weight']],
  // Población
  ['nino nina ninos ninas infancia infantil infantiles ninez pediatrico pediatrica', ['child', 'pediatric', 'paediatric', 'infan']],
  ['joven jovenes juventud', ['young', 'youth', 'adolescen', 'early onset']], ['adolescente adolescentes adolescencia', ['adolescen', 'teen']], ['hermano hermanos hermanas', ['sibling']], ['familia familias familiar', ['famil']],
  ['mujer mujeres', ['women', 'woman', 'female']], ['hombre hombres varon varones', ['men', 'man', 'male']],
  ['sexo sexos', ['sex']], ['mayor mayores anciano ancianos ancianas', ['older', 'elder']], ['viejo viejos vieja viejas', ['aged', 'old', 'older']],
  ['madre madres materno materna maternos', ['mother', 'maternal']], ['padre padres paterno paterna', ['father', 'paternal', 'parent']],
  ['embarazo embarazos embarazada embarazadas gestacion gestacional', ['pregnan', 'gestation']], ['parto nacimiento', ['birth', 'delivery']],
  ['gemelo gemelos gemelas mellizos', ['twin']], ['nieto nietos descendencia', ['offspring', 'transgeneration', 'intergeneration']],
  ['afroamericano afroamericana afroamericanos afroamericanas', ['african american', 'black']],
  ['raton ratones', ['mice', 'mouse', 'murine']], ['rata ratas', ['rat', 'rats']], ['perro perros', ['dog', 'dogs', 'canine']],
  ['gato gatos', ['cat', 'cats', 'feline']], ['caballo caballos', ['horse', 'equine']], ['vaca vacas ganado bovino bovinos', ['cattle', 'bovine', 'cow', 'cows']],
  ['cerdo cerdos', ['pig', 'pigs', 'porcine', 'swine']], ['pez peces', ['fish', 'zebrafish']], ['ave aves pollo pollos', ['bird', 'birds', 'chicken', 'avian']],
  ['mono monos primate primates', ['primate', 'macaque', 'monkey']], ['murcielago murcielagos', ['bat', 'bats']], ['delfin delfines ballena ballenas', ['dolphin', 'whale', 'cetacean']],
  ['oveja ovejas', ['sheep', 'ovine']], ['cabra cabras', ['goat']], ['abeja abejas', ['bee', 'bees', 'honeybee']], ['arroz', ['rice']], ['trigo', ['wheat']], ['maiz', ['maize']], ['carpa carpas', ['carp']],
  ['planta plantas', ['plant', 'plants', 'arabidopsis']], ['mosca moscas', ['drosophila', 'fly', 'flies']], ['gusano gusanos', ['elegans', 'worm']],
  // Cuerpo
  ['piel cutaneo cutanea', ['skin', 'cutaneous', 'dermal']], ['hueso huesos oseo osea', ['bone', 'osteo']], ['musculo musculos muscular musculares', ['muscle', 'muscular']],
  ['estomago gastrico gastrica', ['gastric', 'stomach']], ['utero uterino uterina', ['uterine', 'uterus', 'endometri']], ['testiculo testiculos testicular', ['testic', 'testis', 'testes']],
  ['semen esperma espermatozoide espermatozoides', ['sperm']], ['ovulo ovulos ovocito ovocitos', ['oocyte', 'egg']], ['lengua', ['tongue']], ['boca bucal oral', ['oral', 'mouth', 'buccal']],
  ['orina urinario urinaria', ['urine', 'urinary']], ['heces fecal', ['fecal', 'faecal', 'feces', 'stool']], ['cabello pelo', ['hair']], ['rodilla', ['knee']], ['cadera', ['hip']], ['columna vertebral vertebra', ['spine', 'spinal', 'vertebra']],
  ['garganta laringe laringeo', ['laryn', 'throat']], ['ojo ojos ocular', ['eye', 'ocular', 'retin']], ['oido oidos audicion', ['hearing', 'ear', 'cochlea']],
  ['diente dientes dental', ['dental', 'tooth', 'teeth']], ['grasa graso adiposo', ['fat', 'adipose', 'adipos']], ['vaso vasos vascular', ['vascular', 'vessel']],
  ['ganglio ganglios linfatico linfatica', ['lymph']], ['nervio nervios nervioso', ['nerve', 'neural', 'nervous']], ['cordon', ['cord']],
  ['intestino intestinal', ['intestin', 'gut', 'bowel']], ['muestra muestras', ['sample']], ['huella huellas firma firmas', ['signature', 'fingerprint']],
  // Mente
  ['memoria', ['memory']], ['cognicion cognitivo cognitiva cognitivos cognitivas', ['cognit']], ['trastorno trastornos', ['disorder']], ['conducta comportamiento', ['behavior', 'behaviour']],
  // Compuestos y otros
  ['aprendizaje', ['learning']], ['anticuerpo anticuerpos', ['antibod']], ['aminoacido aminoacidos', ['amino acid']], ['azucar', ['sugar', 'glucose']], ['sulfuro', ['sulfide', 'sulphide']], ['hierro', ['iron']], ['plomo', ['lead exposure', 'lead', 'blood lead']], ['hormona hormonas hormonal', ['hormon']],
  ['mutacion mutaciones mutado mutada', ['mutation', 'mutant', 'mutated']], ['gen genes', ['gene', 'genes']], ['dano danos', ['damage', 'injury']], ['reparacion', ['repair']],
  ['crecimiento', ['growth']], ['desarrollo', ['development']], ['regeneracion', ['regenerat']], ['rejuvenecimiento rejuvenecer', ['rejuvenat', 'reversal', 'revers']]
]);

// Casi todo el catálogo trata de esto. Ordena los resultados, pero no los filtra.
const OPCIONALES = new Set(lista('epigenetica epigenetico epigeneticas epigeneticos epigenetic epigenetics metilacion methylation adn dna gen genes gene funcion enfermedad enfermedades'));
const VACIAS = new Set(lista('a al ante aun bajo como con contra cual cuales cuando cuanto de del desde donde dos durante e el ella en entre es esta estan este esto estos estas ha han hay la las le les lo los mas me mi muy no o para pero por porque que quien se segun ser si sin sobre son su sus tan tiene tienen tras u un una unas uno unos y ya ' +
  'afecta afectan afectar influye influyen causa causan causas provoca provocan relaciona relacionan relacionado relacionada relacionados relacionadas relacion vinculo vinculado asociado asociada asociados asociadas asociacion asociaciones existe existen puede pueden sirve sirven ayuda ayudan mejora mejoran aumenta reduce estudio estudios articulo articulos investigacion investigaciones evidencia informacion papel rol efecto efectos cambio cambios persona personas gente paciente pacientes humano humana humanos humanas caso casos tipo tipos nivel niveles uso impacto factor factores temprano temprana ' +
  'the of and in for with on to an is are by from how does do what which who between relationship association associated study studies role effect effects patient patients people human humans factor factors'));

// Raíz compartida por cognados. «Temozolomida» y «temozolomide» dan la misma.
export function raiz(palabra) {
  let s = palabra
    .replace(/ph/g, 'f').replace(/th/g, 't').replace(/rh/g, 'r').replace(/ch/g, 'c').replace(/qu(?=[ei])/g, 'c')
    .replace(/k|z/g, 'c').replace(/y/g, 'i').replace(/h/g, '').replace(/ae|oe/g, 'e').replace(/tion/g, 'cion').replace(/ti(?=al)/g, 'ci')
    .replace(/mpt/g, 'nt').replace(/mf/g, 'nf').replace(/nm/g, 'm').replace(/(.)\1/g, '$1')
    .replace(/^e(?=s[^aeiou])/, '').replace(/s$/, '').replace(/idade?$/, 'iti');
  while (s.length > 4 && /[aeiou]$/.test(s)) s = s.slice(0, -1);
  return s;
}

const sumar = (m, k, i) => { const v = m.get(k); if (!v) m.set(k, [i]); else if (v[v.length - 1] !== i) v.push(i); };

export function preparar(datos) {
  const filas = datos.rows, titulos = new Map(), revistas = new Map(), nombres = new Map(), raices = new Map();
  const lineas = filas.map((r, i) => {
    const palabras = trocear(r.t);
    for (const p of palabras) sumar(titulos, p, i);
    for (const c of r.cpg) sumar(titulos, c, i);
    for (const p of trocear(r.j)) sumar(revistas, p, i);
    sumar(nombres, trocear(r.j).join(' '), i);
    return ' ' + palabras.join(' ') + ' ';
  });
  for (const p of titulos.keys()) if (p.length > 4 && !/\d/.test(p)) { const k = raiz(p); raices.has(k) ? raices.get(k).push(p) : raices.set(k, [p]); }
  return {datos, filas, lineas, titulos, revistas, nombres, raices, vocabulario: [...titulos.keys()], genes: new Set(datos.genes)};
}

// Palabras del catálogo que corresponden a una forma. Las de hasta tres letras o con cifras deben ser idénticas.
function palabrasDe(ix, forma, margen = 40) {
  if (forma.length < 4 || /\d/.test(forma)) return ix.titulos.has(forma) ? [forma] : [];
  return ix.vocabulario.filter(p => p.startsWith(forma) && p.length - forma.length <= margen);
}
function cognados(ix, palabra) {
  if (palabra.length < 5 || /\d/.test(palabra)) return [];
  const q = raiz(palabra);
  if (q.length < 5) return palabra.length < 6 ? [] : (ix.raices.get(q) || []).filter(p => p.length >= 6);
  const out = [];
  for (const [k, ps] of ix.raices) {
    let c = 0;
    while (c < q.length && q[c] === k[c]) c++;
    const largo = Math.max(q.length, k.length);
    if (k === q || (c === q.length && k.length - c <= (c >= 7 ? 4 : 3)) || (c >= 6 && c >= .75 * largo && largo - c <= 4)) out.push(...ps);
  }
  return out;
}

function enTexto(ix, formas, margen) {
  const docs = new Set(), vistas = new Map();
  for (const f of formas) {
    if (f.includes(' ')) {
      let n = 0;
      ix.lineas.forEach((l, i) => { if (l.includes(' ' + f)) { docs.add(i); n++; } });
      if (n) vistas.set(f, n);
    } else for (const p of palabrasDe(ix, f, margen)) { const v = ix.titulos.get(p); vistas.set(p, v.length); for (const i of v) docs.add(i); }
  }
  return {docs, vistas};
}
function muestra(vistas) {
  const xs = [...vistas].sort((a, b) => b[1] - a[1]).map(x => x[0]), otra = xs.find(x => x.slice(0, 5) !== xs[0].slice(0, 5));
  return otra ? xs[0] + ' / ' + otra : xs[0] || '';
}

function etiquetado(ix, enTitulo, enResumen, extra = []) {
  const pesos = new Map();
  ix.filas.forEach((r, i) => { if (enTitulo(r)) pesos.set(i, 1); else if (enResumen(r)) pesos.set(i, .4); });
  for (const p of extra) for (const i of ix.titulos.get(p) || []) pesos.set(i, 1);
  return pesos;
}
const iguales = docs => new Map([...docs].map(i => [i, 1]));

function interpretar(ix, palabra) {
  const base = {palabra, opcional: OPCIONALES.has(palabra)};
  if (/^\d{5,10}$/.test(palabra)) return {...base, etiqueta: 'PMID ' + palabra, pesos: iguales(ix.filas.flatMap((r, i) => r.id === palabra ? [i] : []))};
  if (/^(19|20)\d\d$/.test(palabra)) return {...base, etiqueta: palabra, pesos: iguales(ix.filas.flatMap((r, i) => r.y === palabra ? [i] : []))};
  const gen = ALIAS.get(palabra) || (ix.genes.has(palabra.toUpperCase()) && palabra.toUpperCase());
  if (gen) return {...base, etiqueta: gen, pesos: etiquetado(ix, r => r.gt.includes(gen), r => r.g.includes(gen), GENES[gen])};
  const area = AREAS.get(palabra), tejido = TEJIDOS.get(palabra);
  if (area) return {...base, etiqueta: ix.datos.areas[area], pesos: etiquetado(ix, r => r.a.includes(area), r => r.b.includes(area))};
  if (tejido) return {...base, etiqueta: tejido, pesos: etiquetado(ix, r => r.st.includes(tejido), r => r.s.includes(tejido))};
  const conocidas = VOCABULARIO.get(palabra);
  const {docs, vistas} = conocidas ? enTexto(ix, conocidas) : enTexto(ix, [palabra], palabra.length < 7 ? 3 : 5);
  if (!conocidas) for (const p of cognados(ix, palabra)) { const v = ix.titulos.get(p); vistas.set(p, v.length); for (const i of v) docs.add(i); }
  if (docs.size) return {...base, etiqueta: muestra(vistas), pesos: iguales(docs)};
  return {...base, etiqueta: 'revista: ' + palabra, pesos: iguales(ix.revistas.get(palabra) || [])};
}

function terminos(ix, consulta) {
  const palabras = trocear(consulta), entera = palabras.join(' ');
  if (palabras.length > 1 && ix.nombres.has(entera)) return [{palabra: entera, etiqueta: 'revista: ' + ix.filas[ix.nombres.get(entera)[0]].j, pesos: iguales(ix.nombres.get(entera))}];
  const out = [];
  let resto = ' ' + entera + ' ';
  for (const [frase, valor] of FRASES) if (resto.includes(' ' + frase + ' ')) {
    resto = resto.replace(' ' + frase + ' ', ' ');
    if (valor.tejido) out.push({palabra: frase, etiqueta: valor.tejido, pesos: etiquetado(ix, r => r.st.includes(valor.tejido), r => r.s.includes(valor.tejido))});
    else { const {docs, vistas} = enTexto(ix, valor); out.push({palabra: frase, etiqueta: muestra(vistas), pesos: iguales(docs)}); }
  }
  for (const p of new Set(trocear(resto))) if (!VACIAS.has(p)) out.push(interpretar(ix, p));
  const vistos = new Set();
  return out.filter(t => !vistos.has(t.etiqueta || t.palabra) && vistos.add(t.etiqueta || t.palabra));
}

// Recopilaciones de resúmenes de congreso, sin un estudio propio. A igual relevancia van al final.
const esSuplemento = r => /^abstract supplement\b/i.test(r.t);

/** Devuelve las filas ordenadas por relevancia y cómo se leyó la consulta. */
export function buscar(ix, consulta, filtro = () => true) {
  const todos = terminos(ix, consulta), sinCoincidencia = todos.filter(t => !t.pesos.size).map(t => t.palabra);
  const utiles = todos.filter(t => t.pesos.size), n = ix.filas.length;
  let exigidos = utiles.filter(t => !t.opcional);
  if (!exigidos.length) exigidos = utiles;
  const puntos = new Map(), cuenta = new Map();
  for (const t of utiles) {
    const idf = Math.log(1 + n / t.pesos.size), cuentaPara = exigidos.includes(t);
    for (const [i, w] of t.pesos) { puntos.set(i, (puntos.get(i) || 0) + w * idf * (cuentaPara ? 1 : .3)); if (cuentaPara) cuenta.set(i, (cuenta.get(i) || 0) + 1); }
  }
  let ids = todos.length && !utiles.length ? [] : ix.filas.map((_, i) => i).filter(i => (cuenta.get(i) || 0) === exigidos.length && filtro(ix.filas[i]));
  let parcial = false;
  if (!ids.length && exigidos.length > 1) {
    const mejor = Math.max(0, ...[...cuenta].filter(([i]) => filtro(ix.filas[i])).map(x => x[1]));
    if (mejor) { parcial = true; ids = [...cuenta].filter(([i, c]) => c === mejor && filtro(ix.filas[i])).map(x => x[0]); }
  }
  const nota = i => Math.round((puntos.get(i) || 0) * 1000);
  ids.sort((a, b) => nota(b) - nota(a) || esSuplemento(ix.filas[a]) - esSuplemento(ix.filas[b]) || ix.filas[a].rev - ix.filas[b].rev || ix.filas[b].y - ix.filas[a].y || ix.filas[b].id - ix.filas[a].id);
  return {filas: ids.map(i => ix.filas[i]), terminos: utiles.map(({palabra, etiqueta, opcional, pesos}) => ({palabra, etiqueta, opcional: !!opcional, total: pesos.size})), sinCoincidencia, parcial};
}
