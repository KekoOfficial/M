# 🛠️ INSTALACIÓN EN TERMOX

Ejecuta estos comandos uno por uno:

```bash
# 1. Sistema Base
pkg update && pkg upgrade -y
pkg install python ffmpeg termux-setup-storage -y

# 2. Permisos de Galería
termux-setup-storage

# 3. Librerías PRO
pip install yt-dlp rich requests mutagen

# 4. Iniciar
python main_cola.py
```
