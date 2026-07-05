# Guía de Instalación M-PRO

### 📱 Termux (Android)
1. Instala Python y FFmpeg:
   ```bash
   pkg install python ffmpeg -y
   ```
2. Instala las librerías necesarias:
   ```bash
   pip install yt-dlp rich requests mutagen
   ```
3. Ejecuta el programa:
   ```bash
   python main.py
   ```

### 💻 PC (Windows/Linux)
1. Asegúrate de tener Python 3.10+ instalado.
2. Instala FFmpeg y añádelo al PATH.
3. Instala dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecuta:
   ```bash
   python main.py
   ```
