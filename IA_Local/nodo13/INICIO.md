# Integración local del escritorio con RTX 5090

Compara la huella SHA-256 del ZIP con la que muestra la X1 por un canal privado independiente. Extrae en una carpeta nueva. La prueba necesita Python 3.10 o posterior, nvidia-smi en PATH y Ollama en el propio escritorio con un modelo de texto descargado. No requiere habilitar puertos, credenciales ni API externas. No instala software ni modifica los límites de energía. La prueba está prevista para un solo dispositivo NVIDIA de escritorio.

1. Comprueba con nvidia-smi y ollama list el controlador y los modelos disponibles. Desde la carpeta extraída ejecuta python -I -B nodo.py para usar qwen2.5:1.5b, o añade --modelo seguido del nombre exacto de otro modelo de texto local. Si falta software, registra el requisito sin desactivar las protecciones.
2. El programa coteja la huella de la selección de títulos y verifica el nombre de la GPU, temperatura al inicio y al final de cada consulta, y presencia del modelo en memoria de vídeo según Ollama. Interrumpe si una lectura alcanza 80 °C, umbral conservador elegido para este ensayo. Son cuatro preguntas breves, sin prueba sostenida ni cambios térmicos. Se permiten abstenciones. No acredita uso exclusivo de la GPU.
3. Devuelve únicamente RTX5090-F13.json por una vía privada. En la X1, desde LABORATORIO, ejecuta Edicion/.venv/Scripts/python.exe IA_Local/nodo13/cotejar.py seguido de la ruta del archivo. No se ejecuta contenido del JSON. Confirmar el origen aparte. Una nueva ejecución necesita otra carpeta para resguardar el registro anterior.

[Salida de nvidia-smi](https://docs.nvidia.com/deploy/nvidia-smi/index.html) y [modelos cargados de Ollama](https://docs.ollama.com/api/ps).
