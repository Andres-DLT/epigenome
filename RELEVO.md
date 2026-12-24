# Fase 16 · epigenome

Para Codex y Claude Code. Revisar este archivo y README.md al retomar desde main. Registrar pruebas y pendientes en cada cambio. Mantener las respuestas de IA como borradores locales hasta revisión. Nunca subir secretos, claves, archivos de custodia ni datos personales.

Ejecutar python fase16.py. Catálogo de 10 000 PMID únicos. Menciones literales en títulos sin distinguir mayúsculas y con límites de palabra. SFRP1 aparece en 57 títulos y TMEFF2 en 3. Dos registros SFRP1 carecen de DOI en este corte. Pendiente revisar cohortes y criterios de inclusión por PMID. Las menciones no validan biomarcadores.

GitHub conserva el punto de partida. La X1 compara la revisión con main antes de ejecutar pruebas locales. Una nueva revisión requiere revisión local. El relevo por cuota se limita al redactor local de informes y no transfiere sesiones de escritorio.

## Búsqueda en español · 24 dic 2026

La página pública usa busqueda.js. Reconoce términos médicos en español, palabras con la misma raíz en inglés, sinónimos de genes y preguntas completas. Busca palabras enteras en los títulos y ordena por relevancia. Muestra cómo interpretó cada consulta y avisa de los términos sin coincidencias. indice.json y el motor local no cambiaron.

Ejecutar node --test "pruebas/*.test.mjs" con Node 22.7 o superior. Pasaron 9 pruebas. En 52 consultas redactadas antes de medir, el artículo esperado apareció en la primera página en 38 casos, frente a 2 con la versión anterior. Las búsquedas vacías bajaron de 50 a 2. Las consultas parten de títulos del catálogo, por lo que favorecen esa coincidencia.

Pendiente probar con consultas de usuarios reales. Sigue pendiente revisar cohortes y criterios de inclusión por PMID.

## Suplementos de congreso y revisión por PMID · 24 dic 2026

Los suplementos 43209890 y 43215852 ya no encabezan el listado sin búsqueda. A igual relevancia van al final. Siguen en el catálogo y se encuentran por PMID o por título. Pasaron las 10 pruebas de búsqueda, fase16.py y las 5 pruebas de EpiGenome.

Hay un borrador local de cohortes y criterios de inclusión para los 60 PMID de SFRP1 y TMEFF2, hecho con lectura asistida por IA. No está en el repositorio. Criterio de inclusión aprobado por el autor el 24 dic 2026. Se incluyen estudios que midan metilación del ADN de SFRP1 o TMEFF2 en muestras humanas de cáncer o lesión precursora, con N conocido. Se excluyen tejido sano y lesiones benignas. Pendiente registrar la decisión humana de cada PMID antes de publicar resultados.
