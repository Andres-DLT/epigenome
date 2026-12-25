# Fase 16 · epigenome

Para Codex y Claude Code. Revisar este archivo y README.md al retomar desde main. Registrar pruebas y pendientes en cada cambio. Mantener las respuestas de IA como borradores locales hasta revisión. Nunca subir secretos, claves, archivos de custodia ni datos personales.

Ejecutar python fase16.py. Catálogo de 10 000 PMID únicos. Menciones literales en títulos sin distinguir mayúsculas y con límites de palabra. SFRP1 aparece en 57 títulos y TMEFF2 en 3. Dos registros SFRP1 carecen de DOI en este corte. Cohortes y criterios revisados por PMID en cohortes.md. Las menciones no validan biomarcadores.

GitHub conserva el punto de partida. La X1 compara la revisión con main antes de ejecutar pruebas locales. Una nueva revisión requiere revisión local. El relevo por cuota se limita al redactor local de informes y no transfiere sesiones de escritorio.

## Búsqueda en español · 24 dic 2026

La página pública usa busqueda.js. Reconoce términos médicos en español, palabras con la misma raíz en inglés, sinónimos de genes y preguntas completas. Busca palabras enteras en los títulos y ordena por relevancia. Muestra cómo interpretó cada consulta y avisa de los términos sin coincidencias. indice.json y el motor local no cambiaron.

Ejecutar node --test "pruebas/*.test.mjs" con Node 22.7 o superior. Pasaron 9 pruebas. En 52 consultas redactadas antes de medir, el artículo esperado apareció en la primera página en 38 casos, frente a 2 con la versión anterior. Las búsquedas vacías bajaron de 50 a 2. Las consultas parten de títulos del catálogo, por lo que favorecen esa coincidencia.

Pendiente probar con consultas de usuarios reales.

## Suplementos de congreso y revisión por PMID · 24 dic 2026

Los suplementos 43209890 y 43215852 ya no encabezan el listado sin búsqueda. A igual relevancia van al final. Siguen en el catálogo y se encuentran por PMID o por título. Pasaron las 10 pruebas de búsqueda, fase16.py y las 5 pruebas de EpiGenome.

La revisión de los 60 PMID de SFRP1 y TMEFF2 está en cohortes.md y cohortes.csv, hecha con lectura asistida por IA y con la decisión del autor en cada PMID. Criterio de inclusión aprobado por el autor el 24 dic 2026. Se incluyen estudios que midan metilación del ADN de SFRP1 o TMEFF2 en muestras humanas de cáncer o lesión precursora, con N conocido. Se excluyen tejido sano y lesiones benignas. Quedan 28 incluidos, 25 excluidos, 5 que no son cohortes y 2 no evaluables por falta del texto completo, 27570179 y 42594497.

Las incoherencias de los 28 incluidos se contrastaron con los textos disponibles, también con IA. De 12 solo se leyó el resumen. Pasaron 13 pruebas de Node, fase16.py y 5 de EpiGenome. Pendiente la revisión humana de ese contraste, los suplementos y los dos no evaluables. No sumar como independientes las series con posible solapamiento.
