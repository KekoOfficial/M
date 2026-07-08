import os
import yt_dlp
import re
from configuracion.base import CARPETA_TIKTOK
from configuracion.limites import REINTENTOS_AUTOMATICOS
from nucleo.logger_pro import logger
from nucleo.motor_descarga import MotorDescargaPRO

class TikTokDownloader:
    def __init__(self):
        self.output_dir = CARPETA_TIKTOK
        os.makedirs(self.output_dir, exist_ok=True)
        self.motor = MotorDescargaPRO()

    def obtener_opciones(self):
        return {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'retries': REINTENTOS_AUTOMATICOS,
            'extractor_args': {'tiktok': {'web_id_from_app': True}}
        }

    def descargar(self, url):
        logger.info(f"[info]Procesando TikTok PRO (MP4): {url[:45]}...[/info]")

        try:
            # Primero intentamos con yt-dlp directamente para máxima calidad
            with yt_dlp.YoutubeDL(self.obtener_opciones()) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    titulo = info.get('title', 'TikTok_Video')
                    logger.info(f"[success]✅ TikTok descargado correctamente: {titulo[:50]}[/success]")
                    return True, titulo
                return False, "Error al extraer info"
        except Exception as e:
            logger.warning(f"[warning]yt-dlp falló en TikTok, error: {str(e)[:50]}...[/warning]")
            return False, str(e)
