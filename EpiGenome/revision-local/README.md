# Guía local de EpiGenome · Revisión de referencias

Los criterios se fijaron en SPEC.md. La unidad es el artículo identificado por PMID. El catálogo del 21 de diciembre, sus resúmenes locales y las marcas de coincidencia proceden de Edicion/epi-ia. Sus huellas se verifican en generar.py. Las pasadas de IA son dos lecturas de un mismo tipo de modelo en contextos separados, una en orden ascendente y otra descendente, sin resultados previos. No son validación independiente ni estimación de exactitud.

## Para quien coordina
Reservar Informes/EpiGenome-Revision.html y el CSV hasta terminar la lectura de ambos revisores. Si vas a leer el lote, evita mirar las clasificaciones de IA antes de registrar decisiones. Las pruebas automáticas usan sesiones simuladas en memoria, sin guardarlas como resultados. No se ha invitado ni contactado a participantes.

## Para cada lector
1. Abrir EpiGenome/revision-local/Lector.html y seleccionar A o B. Trabajar por separado y sin consultar decisiones ajenas. Los identificadores solo diferencian sesiones.
2. Para ver los resúmenes de la X1 usar Cargar resúmenes y seleccionar Edicion/epi-ia/qa/records.json. El lector comprueba la huella y lo lee en memoria sin subirlo. También se puede consultar cada enlace de PubMed. No distribuir los resúmenes.
3. Registrar decisión y motivo. Si falta evidencia, conservar el registro para lectura completa. Descargar el JSON con Guardar lectura antes de salir. Para reanudar usar una copia en blanco, seleccionar el código correcto y pulsar Retomar lectura.
4. Cuando haya dos archivos completos, el coordinador abrirá Informes/EpiGenome-Revision.html y cargará ambos al final de la página. Exportar el CSV y resolver dudas con evidencia del texto completo. Documentar la decisión final aparte. Un archivo con el código esperado no acredita la identidad de la persona.

## Comprobar desde LABORATORIO
    Edicion\.venv\Scripts\python.exe EpiGenome/revision-local/generar.py
    Edicion\.venv\Scripts\python.exe EpiGenome/revision-local/probar.py
    Edicion\.venv\Scripts\python.exe Edicion/verificar-informes-fase2.py

La generación lee EpiGenome/lectura-A.json y lectura-B.json como resultados fijos. No los sobrescribe ni solicita servicios de IA. Las sesiones humanas no se usan como entrada de ese generador. Una nueva búsqueda bibliográfica exige otro corte, nuevas etiquetas y validación propia.
