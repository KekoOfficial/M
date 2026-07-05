import os
import requests
import random
from urllib.parse import urlencode
from configuracion.base import CARPETA_VIDEOS, USER_AGENTS
from nucleo.logger_pro import logger

class InstagramDownloader:
    def __init__(self):
        self.output_dir = os.path.join(CARPETA_VIDEOS, "Instagram")
        os.makedirs(self.output_dir, exist_ok=True)
        self.api_url = "https://sssinstagram.com/api/instagram"
        self.session = requests.Session()

    def obtener_enlace_directo(self, url):
        try:
            headers = {
                "User-Agent": random.choice(USER_AGENTS),
                "X-Requested-With": "XMLHttpRequest",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            payload = urlencode({"url": url})
            resp = self.session.post(self.api_url, data=payload, headers=headers, timeout=15)
            data = resp.json()
            if data.get("success") and data.get("video"):
                return data["video"].get("url") or data["video"].get("download"), data.get("title", "Instagram_Post")
            return None, None
        except:
            return None, None

    def descargar(self, url):
        logger.info(f"[info]Procesando Instagram (MP4): {url}[/info]")
        video_url, titulo = self.obtener_enlace_directo(url)

        if not video_url:
            return False, "No se pudo obtener enlace de Instagram"

        try:
            safe_title = "".join([c for c in titulo if c.isalnum() or c in (' ', '_')]).strip()[:50]
            file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")

            with self.session.get(video_url, stream=True, timeout=30) as r:
                r.raise_for_status()
                with open(file_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

            logger.info(f"[success]✅ Instagram descargado: {safe_title}[/success]")
            return True, safe_title
        except Exception as e:
            return False, str(e)
