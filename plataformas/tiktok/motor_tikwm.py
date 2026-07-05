import os
import requests
import random
from configuracion.base import CARPETA_VIDEOS, USER_AGENTS
from configuracion.limites import ESPERA_ENTRE_PET
from nucleo.logger_pro import logger
import time

class TikTokDownloader:
    def __init__(self):
        self.output_dir = os.path.join(CARPETA_VIDEOS, "TikTok")
        os.makedirs(self.output_dir, exist_ok=True)
        self.session = requests.Session()

    def motor_tikwm(self, url):
        try:
            api_url = "https://api.tikwm.com/"
            payload = {"url": url, "hd": 1}
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            resp = self.session.post(api_url, json=payload, headers=headers, timeout=20)
            data = resp.json()
            if data.get("success") and data.get("data"):
                return data["data"].get("play_hd") or data["data"].get("play"), data["data"].get("title", "TikTok_Video")
            return None, None
        except:
            return None, None

    def descargar(self, url):
        logger.info(f"[info]Procesando TikTok (MP4): {url}[/info]")
        video_url, titulo = self.motor_tikwm(url)

        if not video_url:
            logger.error("[error]No se pudo obtener el enlace de TikTok[/error]")
            return False, "Error al obtener enlace"

        try:
            safe_title = "".join([c for c in titulo if c.isalnum() or c in (' ', '_')]).strip()[:50]
            file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")

            with self.session.get(video_url, stream=True, timeout=30) as r:
                r.raise_for_status()
                with open(file_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)

            logger.info(f"[success]✅ TikTok descargado: {safe_title}[/success]")
            return True, safe_title
        except Exception as e:
            logger.error(f"[error]Error al guardar TikTok: {e}[/error]")
            return False, str(e)
