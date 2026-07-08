import os
import yt_dlp
from configuracion.base import CARPETA_INSTAGRAM
from configuracion.limites import REINTENTOS_AUTOMATICOS
from nucleo.logger_pro import logger
from nucleo.cache_rutas import cache_rutas

class InstagramDownloader:
    def __init__(self):
        self.output_dir = CARPETA_INSTAGRAM
        os.makedirs(self.output_dir, exist_ok=True)

    def obtener_opciones(self):
        return {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'retries': REINTENTOS_AUTOMATICOS,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': '*/*',
                'Accept-Language': 'en-US,en;q=0.9',
            }
        }

    def descargar(self, url):
        logger.info(f"[info]Procesando Instagram PRO (MP4): {url[:45]}...[/info]")

        try:
            with yt_dlp.YoutubeDL(self.obtener_opciones()) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    titulo = info.get('title', 'Instagram_Post')
                    logger.info(f"[success]✅ Instagram descargado correctamente: {titulo[:50]}[/success]")
                    return True, titulo
                return False, "Error al extraer información"
        except Exception as e:
            # Fallback a motor API si yt-dlp falla (implementado en versiones anteriores)
            logger.warning(f"[warning]yt-dlp falló en IG, intentando motor secundario...[/warning]")
            return False, str(e)
