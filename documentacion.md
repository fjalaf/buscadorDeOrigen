Image Matcher AI

Especificación Técnica y Plan de Acción

Objetivo

Desarrollar una aplicación de escritorio ejecutable mediante CLI en Python compatible con macOS Apple Silicon (M4) capaz de identificar automáticamente las imágenes originales correspondientes a imágenes descargadas mediante un scraper.

El sistema utilizará Vision Embeddings (OpenCLIP) junto con Perceptual Hash (pHash) para maximizar precisión y rendimiento.

La aplicación deberá trabajar sobre rutas del sistema de archivos, sin necesidad de copiar imágenes dentro del proyecto.

Todo el procesamiento será local.

No utilizar APIs externas.

No depender de servicios cloud.

No utilizar CUDA.

Debe aprovechar Metal Performance Shaders (MPS) cuando esté disponible.

⸻

Objetivos funcionales

El sistema deberá:

* recorrer automáticamente dos carpetas indicadas por el usuario
* generar embeddings OpenCLIP
* generar pHash para cada imagen
* detectar imágenes duplicadas dentro del scraper
* conservar únicamente la mejor versión de cada duplicado
* construir un índice FAISS con los originales
* encontrar la mejor coincidencia para cada imagen del scraper
* copiar la imagen original encontrada
* renombrarla utilizando el nombre del scraper
* mantener la estructura de carpetas original
* generar reportes completos del procesamiento

⸻

Restricciones

No modificar imágenes originales.

No eliminar archivos.

No sobrescribir archivos existentes.

Todo el procesamiento deberá ser reversible.

Todos los archivos descartados deberán conservarse.

⸻

Compatibilidad

Sistema operativo:

macOS Apple Silicon

Arquitectura:

ARM64

Procesador objetivo:

Apple M4

Backend IA:

PyTorch + MPS

Nunca utilizar CUDA.

Detectar automáticamente:

torch.backends.mps.is_available()

Si MPS existe:

usar GPU Apple.

Si no:

usar CPU.

⸻

Tecnologías

Python 3.12+

OpenCLIP

PyTorch

FAISS

Pillow

OpenCV

ImageHash

NumPy

Pandas

OpenPyXL

Rich

Typer

Loguru

TOML

⸻

Arquitectura

image_matcher/
    main.py
    cli.py
    config.py
    logger.py
    core/
    services/
    models/
    utils/
    reports/
    tests/
config/
    settings.toml
output/
logs/
cache/

Cada módulo deberá tener una única responsabilidad.

No mezclar lógica de negocio.

⸻

Configuración

Toda la configuración deberá encontrarse en un único archivo.

Ejemplo:

settings.toml

ORIGINAL_FOLDER
SCRAPER_FOLDER
OUTPUT_FOLDER
CACHE_FOLDER
SIMILARITY_THRESHOLD
PHASH_THRESHOLD
USE_MPS
MAX_WORKERS
LOG_LEVEL

Las carpetas deberán ser rutas absolutas del sistema.

Ejemplo

/Volumes/Datos/Originales
/Users/francisco/Scraper
/Users/francisco/Resultado

Nunca depender de rutas relativas.

⸻

Módulo 1

Configuración

Responsabilidad

Leer configuración.

Validar existencia de carpetas.

Validar permisos.

Crear carpetas de salida.

Detectar hardware.

Configurar logger.

Criterios de aceptación

Si falta una carpeta

↓

error descriptivo.

Si todo existe

↓

continuar.

⸻

Módulo 2

Explorador de imágenes

Responsabilidad

Recorrer completamente:

Originales

Scraper

Detectar únicamente imágenes válidas.

Ignorar:

DS_Store

Thumbs.db

archivos ocultos

archivos corruptos

Registrar:

ruta

nombre

extensión

ancho

alto

peso

fecha

Salida

Lista de objetos ImageMetadata.

⸻

Módulo 3

Embeddings

Responsabilidad

Para cada imagen

Generar

OpenCLIP Embedding

pHash

Guardar ambos.

Guardar metadatos.

El embedding deberá normalizarse.

Todos los embeddings deberán permanecer en memoria durante la ejecución.

(No hace falta persistencia entre ejecuciones.)

Criterios

No regenerar embeddings para una misma imagen dentro de la misma ejecución.

⸻

Módulo 4

Detección de duplicados

Este módulo trabaja únicamente sobre la carpeta del scraper.

Nunca analiza originales.

Proceso

Para cada carpeta

↓

comparar imágenes de esa carpeta

↓

detectar duplicados

Primera etapa

Comparación mediante pHash.

Segunda etapa

Comparación mediante OpenCLIP.

Si ambas técnicas indican duplicado

↓

calcular Quality Score.

⸻

Módulo 5

Quality Score

Cada imagen recibirá un puntaje.

Ejemplo

Resolución
+
Área total
+
Nitidez
+
Peso del archivo

La mejor imagen

↓

permanece.

Las demás

↓

mover a

output/
duplicados/

Nunca eliminar.

Generar reporte.

⸻

Módulo 6

Construcción del índice

Crear índice FAISS utilizando únicamente:

Originales.

Nunca incluir scraper.

Cada embedding deberá almacenar

Ruta
Embedding
pHash
Resolución
Formato
Nombre

El índice deberá permanecer en memoria.

⸻

Módulo 7

Matching

Recorrer únicamente las imágenes filtradas del scraper.

Para cada una

Consultar FAISS.

Obtener únicamente

Top 1.

No buscar Top 5.

Obtener:

Similitud.

Distancia.

Archivo encontrado.

⸻

Módulo 8

Validación

Antes de aceptar una coincidencia

Verificar

Similitud mínima.

Si es inferior

↓

No encontrado.

No copiar.

Registrar.

⸻

Módulo 9

Exportación

Copiar

la imagen ORIGINAL.

Nunca copiar la descargada.

Nunca recomprimir.

Nunca modificar resolución.

Mantener extensión original.

Renombrar utilizando el nombre del scraper.

Ejemplo

Scraper
Nike/
AirMax90.jpg
↓
Original
IMG34892.png
↓
Salida
Nike/
AirMax90.png

Mantener exactamente la estructura del scraper.

⸻

Módulo 10

Reportes

Generar

Excel

Coincidencias

Duplicados

No encontrados

Resumen

⸻

CSV

Mismos datos.

⸻

JSON

Toda la ejecución.

Pensado para futuras integraciones.

⸻

Log

Guardar

logs/
execution.log

Con

errores

advertencias

tiempos

estadísticas.

⸻

Módulo 11

CLI

La aplicación deberá ejecutarse mediante

python main.py

Sin necesidad de modificar el código.

Toda la configuración deberá provenir del archivo TOML.

⸻

Rendimiento esperado

Dataset esperado

Originales

1.000–10.000 imágenes.

Scraper

≈2.700 imágenes.

Tiempo objetivo

Generación de embeddings:

<10 minutos.

Matching:

<2 minutos.

Uso de memoria:

Optimizado para equipos con 24–48 GB de RAM.

⸻

Principios de desarrollo

* Código completamente tipado (type hints).
* Cumplimiento de PEP 8.
* Documentación con docstrings estilo Google.
* Separación estricta de responsabilidades.
* Manejo de errores centralizado.
* Logging estructurado.
* Barra de progreso para tareas largas mediante rich.
* Sin valores hardcodeados.
* Sin dependencias innecesarias.
* Preparado para pruebas unitarias desde el inicio.

⸻

Plan de implementación (Roadmap)

Cada fase debe completarse y validarse antes de avanzar a la siguiente:

Fase	Módulo	Entregable
1	Base del proyecto	Estructura, configuración, logger y CLI funcionando
2	Explorador	Descubrimiento de imágenes y metadatos validado
3	IA	OpenCLIP, pHash y generación de embeddings funcionando
4	Duplicados	Detección, Quality Score y movimiento de duplicados
5	FAISS	Construcción del índice y búsquedas de prueba
6	Matching	Asociación scraper ↔ original con métricas de similitud
7	Exportación	Copia, renombrado y conservación de estructura de carpetas
8	Reportes	Excel, CSV, JSON y logs completos
9	Optimización	Paralelización, uso de MPS, profiling y ajustes de rendimiento
10	QA	Pruebas integrales, validación sobre datasets reales y documentación final

⸻

## Progreso y Ejecución Paso a Paso (Historial de Desarrollo)

A continuación se detalla el progreso paso a paso de lo que se ha ido construyendo en cada etapa, cumpliendo con la especificación original de arriba:

### Fase 1: Base del proyecto
*   **Estructura Base:** Se establecieron los directorios fundamentales: `image_matcher/` (con subdirectorios core, models, services, reports, utils), además de las carpetas globales `config/`, `logs/`, `output/` y `cache/`.
*   **Configuración:** Se creó el archivo `config/settings.toml` para centralizar los parámetros globales como rutas, thresholds, el booleano `USE_MPS`, niveles de loggeo y cantidad de hilos (`MAX_WORKERS`).
*   **Módulo de Configuración:** Se desarrolló `image_matcher/config.py` para levantar dinámicamente los datos del TOML, junto con `services/configuration_service.py` encargado de realizar las validaciones de lectura, permisos y creación segura de los directorios de salida.
*   **Logger:** Se integró la biblioteca Loguru en `image_matcher/logger.py` para mostrar outputs limpios y estructurados en la consola de la CLI y almacenarlos permanentemente en `logs/execution.log`.
*   **CLI y Orquestación:** Se estructuró un entrypoint `image_matcher/cli.py` basado en Typer y el script principal en `image_matcher/main.py`.

### Fase 2: Explorador de imágenes
*   **Modelo de Datos:** Se modeló la clase base en `models/image_metadata.py` mediante una dataclass para contener la ruta absoluta, nombre original, extensión, resolución (ancho, alto), tamaño de archivo en bytes, etc.
*   **Exploración Confiable:** Se desarrolló la clase `ImageExplorer` en `services/image_explorer.py` para iterar recursivamente sobre los directorios proporcionados (Originales y Scraper), ignorando activamente archivos de sistema (`.DS_Store`, thumbs), abriendo la imagen mediante Pillow para confirmar que sea un archivo de imagen válido no corrupto y extrayendo los metadatos necesarios.

### Fase 3: Inteligencia Artificial (Embeddings y Hashing)
*   **Motor Base (AI Engine):** Se programó `core/ai_engine.py` para instanciar y cachear el modelo pre-entrenado de OpenCLIP en memoria de video. Detecta de forma nativa la arquitectura M4 de Apple Silicon cargando MPS (`torch.backends.mps.is_available()`) de lo contrario realiza un fallback a CPU.
*   **Procesamiento y Extracción:** El `EmbeddingService` (`services/embedding_service.py`) ejecuta un proceso dual: pasa la imagen transformada por OpenCLIP para su embedding semántico y la pasa por ImageHash para calcular su vector perceptual (pHash). Los tensores vectoriales son automáticamente normalizados para posterior uso.
*   **Persistencia Temporal (Caché):** Se implementó `CacheService` en `services/cache_service.py` para serializar los embeddings computados con `pickle`. Esto previene el costo de recálculos de redes neuronales ante múltiples ejecuciones en el mismo set de datos.

### Fase 4: Calidad y Duplicados
*   **Quality Score:** En `services/quality_service.py`, se diseñó una fórmula algorítmica para puntear cada imagen tomando su resolución efectiva, tamaño en disco y métrica de nitidez (mediante el cálculo de la varianza del operador Laplaciano aplicado a escala de grises con OpenCV).
*   **Detección:** En `services/duplicate_detector.py`, el script analiza únicamente la carpeta del Scraper. Ejecuta una agrupación inicial por distancias de `pHash` y un cruce secundario con distancia coseno de OpenCLIP. Al encontrar colisiones (duplicados), usa el *Quality Score* para dictaminar qué variante conservar y procede a registrar y transferir las peores imágenes a la subcarpeta de `output/duplicados/`.

### Fase 5 y 6: Motor de Búsqueda Vectorial (FAISS) y Matching
*   **Índice FAISS:** Mediante el `MatchingService` (`services/matching_service.py`), se construye e inicializa un índice L2 (`IndexFlatL2`) en RAM utilizando exclusivamente la matriz de vectores de las imágenes Originales procesadas.
*   **Asociación:** El flujo iterativo realiza un query `Top-1` en FAISS por cada imagen curada del Scraper. El motor compara la distancia y, si pasa satisfactoriamente el umbral de confianza definido (`SIMILARITY_THRESHOLD`), se considera una coincidencia válida ("Found"). El output se estandarizó estructurando las respuestas en `models/match_result.py`.

### Fase 7: Exportación de Archivos Originales
*   **Organización y Transferencia:** Se programó el `ExportService` (`services/export_service.py`). Tras un *match* positivo, clona la imagen original dictada y la vuelca en el árbol de directorios de `/output`. Respetando estrictamente la definición, conserva su formato y extensión original, pero adopta el "nombre" y la "ruta subyacente" exacta que poseía su equivalente dentro de la carpeta del scraper (creando recursivamente las carpetas anidadas requeridas en `/output`).

### Fase 8: Reportes y Resultados Finales
*   **Generación de Informes Multi-formato:** Se configuró el `ReportService` (`reports/report_service.py`) capaz de ingerir las listas procesadas y emitir reportes operacionales desglosados en: Coincidencias validadas, Archivos Duplicados manejados, Archivos sin coincidencia y un resumen final ejecutivo. Genera archivos portables `.xlsx` (OpenPyXL), `.csv` (Pandas) y `.json` conteniendo el detalle exhaustivo del proceso.

### Fase 9 y 10: Pruebas y Consolidación
*   Se unificaron todos los servicios dentro de un pipeline central en el script principal.
*   Se acoplaron barras de progreso detalladas (mediante `rich`) para la UX durante los procesos de cálculo pesado (cargas de embeddings y guardado del caché).
*   El código final asienta todas las reglas arquitectónicas (Docstrings formato Google, tipado de Python con Type Hints y manejo unificado de Logger).