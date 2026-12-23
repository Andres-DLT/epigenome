# EpiGenome · Conectar y comparar modelos

1. Abre el panel privado, entra en EpiGenome · 500 publicaciones y elige Modelos. Los perfiles se leen en la X1, sin exponer las credenciales al navegador.
2. Para probar un modelo conversacional local que ya esté en Ollama, selecciona Actualizar modelos. Para otro servicio, configura EpiGenome/motor10/perfiles.json en la X1. Se distribuye vacío. perfiles.ejemplo.json ilustra dos posibilidades. Copia únicamente los perfiles correspondientes a servidores de confianza operativos.
3. En Biblioteca, elige Leer y comparar, el criterio de lectura y uno o dos motores. Cada uno selecciona un pasaje de la misma lista de hasta seis segmentos del resumen público. Si no hay pasajes, no se llama al modelo. La opción léxica siempre puede funcionar sin generación. La búsqueda y el índice no dependen del proveedor.
4. Confirma cada resultado con el registro original. Una discrepancia sirve para revisar el resumen. No demuestra una contradicción entre estudios.

## Ejemplo de perfil local

```json
[
  {"id":"mi-chat","nombre":"Chat local","model":"nombre-instalado","tipo":"chat","url":"http://127.0.0.1:1234/v1/chat/completions"},
  {"id":"mi-vector","nombre":"Comparación vectorial","model":"modelo-vectorial","tipo":"embed","url":"http://127.0.0.1:11434/api/embed"}
]
```

Elige un identificador único en minúsculas, números, guion o guion bajo. No uses local ni el prefijo ollama-. La URL es el punto de entrada completo, sin credenciales, fragmentos ni parámetros de consulta. Tras guardar un JSON válido, pulsa Actualizar modelos. Para revertir vuelve al archivo anterior. Las familias aceptadas son contratos de intercambio y requieren que el servidor y modelo concretos implementen esa interfaz.

| tipo | Contrato |
|---|---|
| ollama | Chat local con message.content |
| chat | Chat compatible con choices[0].message.content |
| respuestas | Lectura de output[0].content[0].text |
| mensajes | Lectura de content[0].text |
| json | plantilla con $MODEL y $PROMPT en valores, ruta como lista de claves o índices |
| embed | Vectores en embeddings en orden de entrada |
| embeddings | data con index y embedding |
| rerank | Entrada query, documents y top_n, salida results[0].index desde cero |

Los cinco contratos de generación deben devolver solo un número del 1 al número de pasajes, o 0 para abstenerse. El adaptador vectorial utiliza similitud coseno, con la consulta como primera entrada. Se abstiene si ninguna similitud es positiva. Un modelo con otro formato necesita un adaptador. Los modelos solo de vectores de Ollama se deben declarar con embed aunque aparezcan en el inventario de chat.

## Privacidad y operación

Los perfiles externos están desactivados. Para una futura integración fuera del equipo se exige HTTPS, permitir_remoto habilitado explícitamente y confirmación en el panel para cada consulta. No activar servicios de pago sin autorización. Si el servidor requiere clave se acepta clave_env con un nombre de variable que empiece por LAB_IA_ y autorizacion bearer o x-api-key. No incluyas el valor en archivos JSON. El carácter local identifica el destino inmediato, no las políticas de retransmisión del proveedor. Usa solo servidores y modelos de confianza.

Durante la prueba se usó Qwen 2.5 1.5B de la X1 y una referencia léxica. Los ocho contratos se comprobaron con un simulador local en Edicion/modelos10_test.py. No se ha probado cada proveedor comercial ni se usaron credenciales de pago. Las sugerencias de modelos no se incorporan automáticamente como evidencia.
