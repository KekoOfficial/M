import re

class Detector:
    @staticmethod
    def detect(url: str) -> str:
        url = url.strip().lower()
        if any(domain in url for domain in ["youtube.com", "youtu.be", "music.youtube.com"]):
            return "youtube"
        elif "tiktok.com" in url:
            return "tiktok"
        elif "instagram.com" in url:
            return "instagram"
        elif any(domain in url for domain in ["facebook.com", "fb.watch", "fb.gg"]):
            return "facebook"
        elif url.startswith("http://") or url.startswith("https://"):
            return "generic"
        return "unknown"
