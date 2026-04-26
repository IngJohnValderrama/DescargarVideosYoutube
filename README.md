# YouTube Video Downloader - Documentación

## Tabla de Contenidos
1. [Manual de Usuario](#manual-de-usuario)
2. [Explicación Técnica](#explicación-técnica)
3. [Referencia de Comandos](#referencia-de-comandos)
4. [Solución de Problemas](#solución-de-problemas)

---

## Manual de Usuario

### Requisitos del Sistema

- **Python:** 3.8 o superior
- **FFmpeg:** Requerido para conversiones y fusiones de video/audio
- **Sistema Operativo:** Windows 10/11, macOS, Linux

### Instalación

1. **Clonar o descargar el proyecto**

2. **Crear entorno virtual (recomendado)**
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Instalar FFmpeg**
   - **Windows:** Descargar de https://ffmpeg.org/download.html y agregar al PATH
   - **Linux:** `sudo apt install ffmpeg` o `sudo yum install ffmpeg`
   - **macOS:** `brew install ffmpeg`

### Uso de la Interface Gráfica (GUI)

1. **Ejecutar la aplicación**
```bash
python youtube_downloader_gui.py
```

2. **Pasos para descargar un video:**

   a. **Ingresar URL:** Pegar la URL del video de YouTube en el campo de texto

   b. **Obtener información:** Hacer clic en el botón "Buscar"
      - Se mostrarán: título del video, duración y resoluciones disponibles
      - El menú de resolución se actualizará con las opciones disponibles

   c. **Seleccionar opciones:**
      - **Resolución:** best, 1080p, 720p, 480p, 360p, etc.
      - **Formato:** mp4, webm, mkv, best
      - **Solo Audio (MP3):** Marcar para descargar únicamente el audio

   d. **Seleccionar directorio:** Elegir dónde guardar el archivo descargado

   e. **Descargar:** Hacer clic en el botón "Descargar"

### Uso de la Línea de Comandos (CLI)

**Ver información de un video:**
```bash
python youtube_downloader.py info "https://www.youtube.com/watch?v=VIDEO_ID"
```

**Descargar video en calidad máxima:**
```bash
python youtube_downloader.py download "https://www.youtube.com/watch?v=VIDEO_ID"
```

**Descargar en resolución específica:**
```bash
python youtube_downloader.py download "URL" -q 720p
```

**Descargar en formato específico (mp4):**
```bash
python youtube_downloader.py download "URL" -o "mi_video.%(ext)s"
```

**Descargar solo audio (MP3):**
```bash
python youtube_downloader.py download "URL" --audio-only
```

---

## Explicación Técnica

### Arquitectura del Proyecto

```
youtube_downloader/
├── youtube_downloader.py      # CLI (Interfaz de línea de comandos)
├── youtube_downloader_gui.py  # GUI (Interfaz gráfica)
├── requirements.txt           # Dependencias de Python
└── README.md                  # Este documento
```

### Dependencias

| Paquete | Versión | Propósito |
|---------|---------|-----------|
| yt-dlp | 2026.03.17+ | Descarga de videos de YouTube |
| customtkinter | 5.2.2+ | Interface gráfica moderna |
| ffmpeg-python | 0.2.0+ | Conversión de formatos (requiere FFmpeg externo) |
| darkdetect | 0.8.0+ | Detección de tema oscuro del sistema |

### Cómo funciona la descarga

1. **Extracción de información:** yt-dlp consulta la API de YouTube para obtener formatos disponibles
2. **Selección de formato:** Se construye un selector de formato basado en resolución y tipo de archivo
3. **Descarga:** Se descargan los componentes de video y audio por separado
4. **Fusión:** FFmpeg combina video y audio en el formato final seleccionado

### Configuración de Formatos en yt-dlp

```python
# Formato genérico (mejor calidad)
format_spec = "bestvideo+bestaudio/best"

# Formato con resolución limitada
format_spec = "bestvideo[height<=720]+bestaudio/best"

# Solo audio
format_spec = "bestaudio/best"
```

###merge_output_format

El parámetro `merge_output_format` indica el formato contenedor de salida:
- `mp4` - Contenedor MP4 (mejor compatibilidad)
- `webm` - Contenedor WebM (formato abierto)
- `mkv` - Contenedor Matroska (flexible, usado para alta calidad)
- `None` - Mantiene el formato original de la fusión

### Hilos y UI Responsiva

La GUI usa `threading` para mantener la interface responsiva durante las descargas:

```python
thread = threading.Thread(target=self._start_download, args=(url, directory, quality, output_format, audio_only))
thread.start()
```

Los callbacks de progreso usan `self.after()` para actualizar la UI desde el hilo secundario.

### Cliente de YouTube

Por defecto se usa el cliente `default` (android vr) que proporciona más formatos que el cliente `web` estándar. Esto evita problemas con SABR (Streaming Adaptive BitRate) que limitan los formatos disponibles.

```python
extractor_args = {"youtube": {"player_client": ["default"]}}
```

---

## Referencia de Comandos

### Comandos CLI

| Comando | Descripción |
|---------|-------------|
| `info <url>` | Muestra información y resoluciones disponibles |
| `download <url>` | Descarga el video |

### Opciones de download

| Opción | Descripción | Valor por defecto |
|--------|-------------|-------------------|
| `-o, --output` | Nombre del archivo de salida | `%(title)s.%(ext)s` |
| `-q, --quality` | Resolución máxima | `best` |
| `-d, --directory` | Directorio de descarga | `.` |
| `--audio-only` | Descargar solo audio (MP3) | `False` |
| `--no-tv-client` | Usar cliente tv en vez de default | `False` |

### Ejemplos de comandos completos

```bash
# Ver info de video
python youtube_downloader.py info "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Descargar mejor calidad disponible
python youtube_downloader.py download "URL"

# Descargar en 1080p
python youtube_downloader.py download "URL" -q 1080p

# Descargar en 720p y guardar en carpeta específica
python youtube_downloader.py download "URL" -q 720p -d "C:/Videos"

# Descargar solo audio
python youtube_downloader.py download "URL" --audio-only

# Descargar con nombre personalizado
python youtube_downloader.py download "URL" -o "mi_video.%(ext)s"
```

---

## Solución de Problemas

### "No supported JavaScript runtime could be found"

**Problema:** Falta un runtime de JavaScript para yt-dlp.

**Solución:** Instalar Deno o Node.js:
```bash
# Con deno (más rápido)
pip install deno

# O con Node.js
# Instalar Node.js desde https://nodejs.org/
```

### Error al descargar en mkv

**Problema:** El formato mkv puede no estar disponible para ciertos videos.

**Solución:** Usar mp4 como alternativa, que tiene mejor compatibilidad.

### Descarga lenta

**Causas posibles:**
- Limitación de velocidad por parte de YouTube
- Conexión de red inestable
- Servidor de YouTube saturado

**Solución:** Esperar o intentar en otro momento.

### "Requested format is not available"

**Causa:** La combinación de resolución y formato solicitada no existe.

**Solución:**
1. Usar el comando `info` para ver formatos disponibles
2. Seleccionar una resolución menor
3. Usar formato "best" para dejar que yt-dlp elija

### FFmpeg no encontrado

**Problema:** FFmpeg no está instalado o no está en el PATH.

**Solución:**
1. Descargar FFmpeg desde https://ffmpeg.org/download.html
2. Agregar la carpeta `bin` al PATH del sistema
3. Reiniciar la terminal o sesión

### Problemas con SABR (Streaming Adaptativo)

**Síntomas:** Solo se ven formatos storyboard (mhtml) cuando se usa el cliente `web`.

**Solución:** Usar el cliente `default` que está configurado por defecto.

---

## Formatos de Salida

| Formato | Extensión | Compatibilidad | Notas |
|---------|-----------|----------------|-------|
| MP4 | .mp4 | Universal | Mejor compatibilidad, ampliamente soportado |
| WebM | .webm | Modernos | Formato abierto, menor tamaño |
| MKV | .mkv | Alta | Flexible, usado para 4K y alta calidad |
| Best | .* | Variable | Elige el mejor formato disponible |

---

## Notas de Seguridad y Legal

- **Uso responsable:** Esta herramienta es para uso personal y fines educativos
- **Derechos de autor:** Respeta los derechos de autor al descargar contenido
- **Términos de YouTube:** El uso de herramientas automatizadas puede violar los términos de servicio de YouTube
- **Videos privados:** No intentes descargar contenido que no tienes permiso de acceder

---

## Changelog

### Versión 1.0.0
- Implementación inicial del CLI
- Soporte para descarga de videos
- Comando `info` para ver resoluciones

### Versión 1.1.0
- Interface gráfica (GUI) con customtkinter
- Selección de resolución
- Selección de formato de salida
- Descarga de audio MP3
- Barra de progreso en tiempo real

---

*Documentación creada en Abril 2026*