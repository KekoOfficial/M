import os
import random
import yt_dlp
from configuracion.base import CARPETA_MUSICA, USER_AGENTS
from configuracion.limites import MAX_CONEXIONES_YOUTUBE, MAX_REINTENTOS_RED
from configuracion.formatos import CALIDAD_AUDIO_YOUTUBE
from nucleo.logger_pro import logger

class YouTubeDownloader:
    def __init__(self):
        self.output_dir = CARPETA_MUSICA
        os.makedirs(self.output_dir, exist_ok=True)

    def obtener_opciones(self):
        return {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': CALIDAD_AUDIO_YOUTUBE,
            }],
            'noplaylist': False,
            'ignoreerrors': True,
            'quiet': True,
            'no_warnings': True,
            'concurrent_fragments': MAX_CONEXIONES_YOUTUBE,
            'retries': MAX_REINTENTOS_RED,
            'user_agent': random.choice(USER_AGENTS),
            'extractor_args': {
                'youtube': {
                    'skip_tab_extraction': True,
                    'player_client': ['web', 'android']
                }
            }
        }

    def descargar(self, url):
        logger.info(f"[info]Iniciando descarga YouTube (MP3): {url}[/info]")
        try:
            with yt_dlp.YoutubeDL(self.obtener_opciones()) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    titulo = info.get('title', 'Desconocido')
                    logger.info(f"[success]✅ Descargado: {titulo}[/success]")
                    return True, titulo
                return False, "No se pudo obtener información"
        except Exception as e:
            logger.error(f"[error]Error en YouTube: {str(e)}[/error]")
            return False, str(e)
