import os
import random
import yt_dlp
from config import MP3_DIR, TEMP_DIR, USER_AGENTS

class YouTubeDownloader:
    def __init__(self):
        self.output_dir = MP3_DIR
        self.temp_dir = TEMP_DIR

    def obtener_opciones(self) -> dict:
        return {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'paths': {
                'temp': self.temp_dir,
            },
            'noplaylist': True,
            'ignoreerrors': False,
            'quiet': True,
            'no_warnings': True,
            'user_agent': random.choice(USER_AGENTS),
            'extractor_args': {
                'youtube': {
                    'skip_tab_extraction': True,
                    'player_client': ['web', 'android']
                }
            }
        }

    def descargar(self, url: str) -> tuple[bool, str]:
        try:
            opts = self.obtener_opciones()
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    titulo = info.get('title', 'YouTube_Audio')
                    return True, titulo
                return False, "No se pudo extraer la información del enlace."
        except Exception as e:
            return False, str(e)
