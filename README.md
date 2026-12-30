# EpiGenome · Explorador de literatura sobre metilación y edad

**[Explorar los estudios](https://andres-dlt.github.io/epigenome/)** · [Ficha en el portafolio](https://andres-dlt.github.io/?lang=es&q=epigenome) · [English guide](README.en.md)

Busca un gen y abre una referencia por su PMID, el identificador del artículo en PubMed. El buscador filtra registros bibliográficos y conserva el enlace a la fuente para que puedas distinguir una mención en el título de un hallazgo respaldado por el estudio.

[Código](#guía-del-código) · [Inicio local](#ejecución) · [Verificar el catálogo](#verificar-el-catálogo) · [Desarrollo acumulado](#desarrollo-acumulado)

[Mapa de genes](https://andres-dlt.github.io/epigenome/mapa.html) · [Método](metodo.md) · [Catálogo CSV](catalogo.csv) · [Cohortes por PMID](cohortes.md)

Exploración científica de 10.000 registros de Europe PMC con 22 genes y 536 relaciones bibliográficas. Prueba «SFRP1 cáncer edad» y selecciona «Colon y recto». Descarga la matriz para registrar cohortes, efectos e intervalos. Los filtros se basan en menciones y no acreditan causalidad ni validez clínica.

## Guía del código

El buscador de [`busqueda.js`](busqueda.js) consulta el material bibliográfico del proyecto. Para auditar [`catalogo.csv`](catalogo.csv), ejecuta `python fase16.py` desde la raíz. El control de [`fase16.py`](fase16.py) exige 10 000 PMID numéricos únicos y cuenta menciones de SFRP1 y TMEFF2 en títulos. Esas menciones por sí solas no demuestran una asociación clínica.

### Comprobación práctica

Si dos búsquedas devuelven cifras distintas, comprueba primero los filtros y el campo consultado. El recuento de `fase16.py` se limita a títulos. Abre el PMID de un resultado para revisar su fuente antes de interpretarlo.

## Ejecución

Desde esta carpeta ejecuta `python3 -m http.server 8080 --bind 127.0.0.1` y abre http://127.0.0.1:8080/. La web estática usa títulos, etiquetas y enlaces PMID. Los textos completos y resúmenes originales se consultan en las fuentes. El buscador público aplica reglas y no envía preguntas a modelos externos.

## Verificar el catálogo

Con Python 3 y Node.js 24, desde la raíz del repositorio, ejecuta los mismos controles que [GitHub Actions](.github/workflows/pruebas.yml).

```sh
python fase16.py
python -m unittest discover -s EpiGenome -p "test*.py"
node --test "pruebas/*.test.mjs"
```

El primer comando comprueba los identificadores del catálogo. Los demás revisan los módulos de Python y el buscador web. No necesitas Ollama para estos controles.

## Desarrollo acumulado

- Fases 1–5. Explorador de glioblastoma, revisión, atlas, mapa y regiones CpG. Se conserva la [interfaz histórica](historico.html).
- Fases 6–9. Sondas individuales, réplica por tejidos, validación y clasificación multidisciplinaria. Ver [informe de sondas](sondas.md).
- Fases 10–13. Motor multiconector, series de catálogos y relaciones. Ver [conexiones](conexiones.csv).
- Fases 14–15. Comparación de cuatro modelos en Ollama, mapa y planificación de revisión. Ver [mediciones](modelos.md).

El árbol EpiGenome conserva el código científico y las interfaces de laboratorio. Automatizaciones contiene las rutinas de la estación Windows. Son fuentes históricas con dependencias de cada etapa. La aplicación pública se ejecuta sin ellas. Los procesos locales originales necesitan las bases y cortes completos no publicados, sus huellas y Ollama. No se incluyen perfiles, secretos, resúmenes en bloque ni registros privados. El método de laboratorio describe el corte de origen, no un servicio de inferencia alojado en Pages.

## Nodo RTX

El [kit de escritorio](Nodo-RTX5090-F13.zip) usa títulos de prueba del corte F13. Sigue las [instrucciones](IA_Local/nodo13/INICIO.md) y verifica la huella por un canal independiente. Las pruebas de referencia de CPU no prueban ejecución en GPU. No subir resultados privados al repositorio.

## Licencia y autoría

Creado por **Andres De La Torre F.** ([Andres-DLT](https://github.com/Andres-DLT)). Código e informes propios bajo [licencia MIT](LICENSE). Toda copia o trabajo derivado debe conservar el aviso de copyright con el nombre del autor.

La licencia no cubre material de terceros. Los títulos y metadatos de Europe PMC y PubMed, y los datos de los estudios citados, mantienen las condiciones de sus fuentes. Los iconos Lucide conservan la licencia ISC, y las tipografías Manrope e IBM Plex Mono, la SIL OFL 1.1.
