import os
import random
import yt_dlp
from configuracion.base import CARPETA_MUSICA, USER_AGENTS
from configuracion.limites import MAX_CONEXIONES_YOUTUBE, REINTENTOS_AUTOMATICOS
from configuracion.formatos import CALIDAD_AUDIO_YOUTUBE
from nucleo.logger_pro import logger

class YouTubeDownloader:
    def __init__(self):
        self.output_dir = CARPETA_MUSICA
        os.makedirs(self.output_dir, exist_ok=True)

    def obtener_opciones(self):
        return {
            'format': 'bestaudio[ext=m4a]/bestaudio/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': CALIDAD_AUDIO_YOUTUBE,
            }],
            'noplaylist': False,
            'ignoreerrors': True,
            'quiet': True,
            'concurrent_fragments': MAX_CONEXIONES_YOUTUBE,
            'retries': REINTENTOS_AUTOMATICOS,
            'user_agent': random.choice(USER_AGENTS),
            'extractor_args': {'youtube': {'skip_tab_extraction': True}}
        }

    def descargar(self, url):
        # Convertir canal a lista si es necesario
        if any(x in url for x in ["/@", "/channel/", "/c/", "/user/"]) and "/videos" not in url:
            url = url.split("?")[0].rstrip("/") + "/videos"

        try:
            with yt_dlp.YoutubeDL(self.obtener_opciones()) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    return True, info.get('title', 'YouTube_Audio')
                return False, "Error"
        except Exception as e:
            return False, str(e)
