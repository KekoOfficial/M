import pytest
from unittest.mock import MagicMock, patch
from core.detector import Detector
from core.downloader import Downloader
from core.queue import DownloadQueue

def test_detector():
    assert Detector.detect("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "youtube"
    assert Detector.detect("https://music.youtube.com/watch?v=abc") == "youtube"
    assert Detector.detect("https://youtu.be/abc") == "youtube"
    assert Detector.detect("https://www.tiktok.com/@username/video/12345") == "tiktok"
    assert Detector.detect("https://instagram.com/p/abc") == "instagram"
    assert Detector.detect("https://www.facebook.com/watch/?v=123") == "facebook"
    assert Detector.detect("https://example.com/stream") == "generic"
    assert Detector.detect("not_a_url") == "unknown"

@patch('engines.youtube.YouTubeDownloader.descargar')
@patch('engines.tiktok.TikTokDownloader.descargar')
def test_downloader_routing(mock_tiktok, mock_youtube):
    mock_youtube.return_value = (True, "YouTube Title")
    mock_tiktok.return_value = (True, "TikTok Title")

    dl = Downloader()

    ok, msg = dl.download("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert ok is True
    assert msg == "YouTube Title"
    mock_youtube.assert_called_once_with("https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    ok, msg = dl.download("https://www.tiktok.com/@username/video/12345")
    assert ok is True
    assert msg == "TikTok Title"
    mock_tiktok.assert_called_once_with("https://www.tiktok.com/@username/video/12345")

@patch('core.downloader.Downloader.download')
def test_queue_processing(mock_download):
    mock_download.return_value = (True, "Downloaded Title")

    import queue
    import time

    # Inicializar la cola sin callback
    q = DownloadQueue()

    # Añadir tarea
    ok, msg = q.add("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert ok is True
    assert "añadido" in msg.lower()

    # Esperar a que el worker procese la descarga
    for _ in range(20):
        all_tasks = q.get_all()
        if all_tasks and all_tasks[0]["status"] == "Completado":
            break
        time.sleep(0.1)

    tasks = q.get_all()
    assert len(tasks) == 1
    assert tasks[0]["status"] == "Completado"
    assert tasks[0]["title"] == "Downloaded Title"
