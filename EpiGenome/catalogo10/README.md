# Catálogo F10 · Guía para retomar el trabajo

La entrada operativa es **construir.py**. Se conserva por trazabilidad un prototipo inicial, compilar.py, que espera una cantidad incorrecta de lotes y se detiene en la comprobación inicial. No se usa para producir los datos.

## Uso sin conexión

En LABORATORIO, ejecutar los dos comandos con Python 3.12 o el entorno local.

    Edicion/.venv/Scripts/python.exe EpiGenome/catalogo10/construir.py
    Edicion/.venv/Scripts/python.exe EpiGenome/catalogo10/probar.py

El primer comando reproduce catalogo.json y los informes con los 15 lotes persistidos en cortes/, sin comparar contra datos externos cambiantes. Si los archivos ya existen verifica la igualdad byte por byte y se detiene ante diferencias. Las pruebas incluyen validación del CSV, unicidad, campos requeridos, cruce contra los informes originales, cobertura de elegibles y filtros negativos.

## Captura de datos

base.py realizó una lectura de Experimentos/multi9.sqlite y generó previos.json con los 127 identificadores y títulos del corte anterior. descargar.mjs usó la [API de Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED&format=json&pageSize=1) para recuperar los 123 MED exactos y siete consultas por temas. Para repetir una consulta contra la fuente viva, usar una carpeta nueva con previos.json y descargar.mjs. Conservar los resultados en otro corte y revisar manualmente antes de actualizar fechas, cupos, pruebas y huellas. No se ha añadido ninguna tarea programada ni se ha modificado el actualizador de la fase 9.

## Archivos

- catalogo.json contiene objetos con pmid de texto, title, abstract, doi vacío cuando falta, journal, source, url de PubMed, firstPublicationDate, year según esa fecha, journalYear del índice, publicationStatus, pubType, language, license, pmcid, group y matches. group identifica la primera vía que eligió el registro. matches enumera las consultas en cuyos lotes descargados aparece. No describe las asociaciones científicas.
- manifest.json contiene huellas de los lotes bibliográficos reducidos, motivos de exclusión, PMID fuera de cupo y recuentos. Las huellas responseSha256 de cada lote corresponden a respuestas originales procesadas en memoria antes de conservar únicamente los campos necesarios.
- pendientes.json conserva referencias PPR sin agregar y las fechas posteriores al corte. Esas seis referencias permanecen intactas en el índice previo.
- Informes/EpiGenome-Catalogo10.md y .csv están preparados para consulta local. El CSV no incluye resúmenes. El índice de trabajo sí los conserva, y sus licencias deben revisarse antes de cualquier redistribución.
- Este es un corte de utilidad para desarrollo bibliográfico. El muestreo por términos y cuotas introduce sesgos. Las coincidencias, los metadatos editoriales y la unidad PMID no permiten establecer causalidad, independencia de cohortes, eficacia clínica ni evaluación sistemática de la literatura.
