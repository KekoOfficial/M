import os
import random
import requests
import yt_dlp
from config import MP4_DIR, TEMP_DIR, USER_AGENTS

class TikTokDownloader:
    def __init__(self):
        self.output_dir = MP4_DIR
        self.temp_dir = TEMP_DIR
        self.session = requests.Session()

    def motor_tikwm(self, url: str) -> tuple[str, str]:
        try:
            api_url = "https://api.tikwm.com/"
            payload = {"url": url, "hd": 1}
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            resp = self.session.post(api_url, json=payload, headers=headers, timeout=20)
            data = resp.json()
            if data.get("success") and data.get("data"):
                video_url = data["data"].get("play_hd") or data["data"].get("play")
                titulo = data["data"].get("title", "TikTok_Video")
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
                    return True, info.get('title', 'TikTok_Video')
                return False, "Error al descargar vía yt-dlp"
        except Exception as e:
            return False, str(e)

    def descargar(self, url: str) -> tuple[bool, str]:
        # Intentar con TikWM API primero
        video_url, titulo = self.motor_tikwm(url)
        if video_url:
            try:
                safe_title = "".join([c for c in titulo if c.isalnum() or c in (' ', '_')]).strip()[:50]
                if not safe_title:
                    safe_title = "TikTok_Video"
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

        # Fallback a yt-dlp
        return self.descargar_via_yt_dlp(url)
