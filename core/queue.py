import queue
import threading
import time
from typing import List, Dict, Any, Callable, Optional
from core.detector import Detector
from core.downloader import Downloader

class DownloadQueue:
    def __init__(self, status_callback: Optional[Callable[[Dict[str, Any]], None]] = None):
        self.task_queue = queue.Queue()
        self.downloader = Downloader()
        self.active_task = None
        self.history: List[Dict[str, Any]] = []
        self.status_callback = status_callback
        self.lock = threading.Lock()

        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()

    def add(self, url: str) -> tuple[bool, str]:
        platform = Detector.detect(url)
        if platform == "unknown":
            return False, "Plataforma no soportada o enlace inválido."

        with self.lock:
            task = {
                "id": len(self.history) + 1,
                "url": url,
                "platform": platform,
                "status": "En cola",
                "title": None,
                "error": None
            }
            self.history.append(task)
            self.task_queue.put(task)

        if self.status_callback:
            self.status_callback(task)

        return True, f"Enlace de {platform.upper()} añadido a la cola correctamente."

    def _worker(self):
        while True:
            try:
                task = self.task_queue.get()
                with self.lock:
                    self.active_task = task
                    task["status"] = "Descargando"

                if self.status_callback:
                    self.status_callback(task)

                success, result = self.downloader.download(task["url"])

                with self.lock:
                    if success:
                        task["status"] = "Completado"
                        task["title"] = result
                    else:
                        task["status"] = "Fallido"
                        task["error"] = result
                    self.active_task = None

                if self.status_callback:
                    self.status_callback(task)

                self.task_queue.task_done()
            except Exception as e:
                # Evitar que muera el hilo
                time.sleep(1)

    def get_active(self) -> Optional[Dict[str, Any]]:
        with self.lock:
            return self.active_task

    def get_pending(self) -> List[Dict[str, Any]]:
        with self.lock:
            return [t for t in self.history if t["status"] == "En cola"]

    def get_all(self) -> List[Dict[str, Any]]:
        with self.lock:
            return list(self.history)
