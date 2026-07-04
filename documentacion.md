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