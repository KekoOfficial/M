import os
import random
import yt_dlp
from config import MP4_DIR, TEMP_DIR, USER_AGENTS

class GenericDownloader:
    def __init__(self):
        self.output_dir = MP4_DIR
        self.temp_dir = TEMP_DIR

    def obtener_opciones(self) -> dict:
        return {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'paths': {
                'temp': self.temp_dir,
            },
            'quiet': True,
            'no_warnings': True,
            'user_agent': random.choice(USER_AGENTS)
        }

    def descargar(self, url: str) -> tuple[bool, str]:
        try:
            opts = self.obtener_opciones()
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    titulo = info.get('title', 'Video_Descargado')
                    return True, titulo
                return False, "No se pudo descargar el enlace genérico."
        except Exception as e:
            return False, str(e)
