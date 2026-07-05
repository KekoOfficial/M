import os
import random
import yt_dlp
from configuracion.base import CARPETA_VIDEOS, USER_AGENTS
from configuracion.formatos import CALIDAD_VIDEO_DEFAULT
from nucleo.logger_pro import logger

class FacebookDownloader:
    def __init__(self):
        self.output_dir = os.path.join(CARPETA_VIDEOS, "Facebook")
        os.makedirs(self.output_dir, exist_ok=True)

    def obtener_opciones(self):
        return {
            'format': CALIDAD_VIDEO_DEFAULT,
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'user_agent': random.choice(USER_AGENTS)
        }

    def descargar(self, url):
        logger.info(f"[info]Procesando Facebook (MP4): {url}[/info]")
        try:
            with yt_dlp.YoutubeDL(self.obtener_opciones()) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    titulo = info.get('title', 'Facebook_Video')
                    logger.info(f"[success]✅ Facebook descargado: {titulo}[/success]")
                    return True, titulo
                return False, "Error al extraer info"
        except Exception as e:
            return False, str(e)
