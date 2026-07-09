import os
import random
import requests
from urllib.parse import urlencode
import yt_dlp
from config import MP4_DIR, TEMP_DIR, USER_AGENTS

class InstagramDownloader:
    def __init__(self):
        self.output_dir = MP4_DIR
        self.temp_dir = TEMP_DIR
        self.api_url = "https://sssinstagram.com/api/instagram"
        self.session = requests.Session()

    def motor_sssinstagram(self, url: str) -> tuple[str, str]:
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
                video_url = data["video"].get("url") or data["video"].get("download")
                titulo = data.get("title", "Instagram_Post")
                return video_url, titulo
            return None, None
        except Exception:
            return None, None

    def descargar_via_yt_dlp(self, url: str) -> tuple[bool, str]:
        opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'paths': {
                'temp': self.temp_dir,
            },
            'quiet': True,
            'no_warnings': True,
            'user_agent': random.choice(USER_AGENTS),
        }
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    return True, info.get('title', 'Instagram_Video')
                return False, "Error al descargar vía yt-dlp"
        except Exception as e:
            return False, str(e)

    def descargar(self, url: str) -> tuple[bool, str]:
        video_url, titulo = self.motor_sssinstagram(url)
        if video_url:
            try:
                safe_title = "".join([c for c in titulo if c.isalnum() or c in (' ', '_')]).strip()[:50]
                if not safe_title:
                    safe_title = "Instagram_Video"
                file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")

                headers = {"User-Agent": random.choice(USER_AGENTS)}
                with self.session.get(video_url, headers=headers, stream=True, timeout=30) as r:
                    r.raise_for_status()
                    with open(file_path, "wb") as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                return True, safe_title
            except Exception:
                pass

        return self.descargar_via_yt_dlp(url)
