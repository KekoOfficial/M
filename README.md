# 🚀 M-PRO: Descargador Multired Profesional

![Versión](https://img.shields.io/badge/Versión-PRO--v3.0-magenta)
![Plataformas](https://img.shields.io/badge/Plataformas-YouTube%20|%20TikTok%20|%20IG%20|%20FB-blue)
![Optimización](https://img.shields.io/badge/Optimización-Termux%20|%20Android-green)

**M-PRO** es la evolución definitiva del descargador multired. Reconstruido desde cero con una arquitectura modular avanzada para garantizar velocidad, estabilidad y una experiencia de usuario de "Top Tier".

## 🌟 Características Principales

- 🎵 **YouTube & Music:** Extracción exclusiva de audio **MP3 a 320kbps** con soporte para canales completos y listas.
- 🎬 **TikTok:** Descargas en MP4 de alta calidad **sin marca de agua** (Motor TikWM).
- 📸 **Instagram:** Reels y publicaciones en MP4 (Motor SSSInstagram).
- 👍 **Facebook:** Videos y Reels en máxima calidad MP4.
- 🎨 **Interfaz de Consola:** Diseño visual moderno con paneles, tablas y barras de estado (Rich).
- ⚡ **Modo Extreme Speed:** Descarga paralela multihilo, sesiones persistentes y caché de rutas (15 min) para una velocidad máxima.
- 🧠 **Arquitectura M-PRO:** Estructura modular que separa configuración, núcleo, plataformas y procesadores.

## 📁 Estructura del Proyecto

```text
M-PRO/
├── configuracion/    # Cerebro central (límites, formatos, rutas)
├── nucleo/           # Motor base (logging, validación, duplicados)
├── plataformas/      # Módulos independientes por red social
├── procesadores/     # Transformación de audio/video y organización
├── interfaces/       # UI profesional de consola
└── salida/           # Carpeta final de descargas (Música/Videos)
```

## 🛠️ Instalación en Termux

```bash
# ⚡ Actualizar sistema
pkg update && pkg upgrade -y

# 📦 Instalar dependencias
pkg install python ffmpeg -y
pip install -r requirements.txt

# 🚀 Iniciar
python main.py
```

## 📜 Requisitos
- Python 3.8+
- FFmpeg (para conversión de audio)
- Conexión a Internet
