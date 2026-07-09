# 📥 M-PRO Downloader

An advanced multi-platform downloader optimized for Termux and PC.

## 📁 Project Structure

```text
M-PRO-Downloader/
│
├── run.py                 # Starts the application
├── config.py              # Configuration & Paths
├── requirements.txt       # Python dependencies
├── README.md              # Documentation
│
├── core/
│   ├── detector.py        # Identifies platforms (YouTube, TikTok, Instagram, Facebook, Generic)
│   ├── downloader.py      # Initiates downloads via platform-specific engines
│   └── queue.py           # Multi-threaded download task queue
│
├── engines/
│   ├── youtube.py         # YouTube and YouTube Music → MP3
│   ├── tiktok.py          # TikTok → MP4
│   ├── instagram.py       # Instagram → MP4
│   ├── facebook.py        # Facebook → MP4
│   └── generic.py         # Other platforms → MP4
│
└── downloads/
    ├── MP4/
    ├── MP3/
    └── Temp/
```

## 🚀 Features

- **Platform Detection:** Paste any supported link and the system detects the platform automatically.
- **Async Queue:** If a download is already in progress, the link goes straight into the queue and starts automatically when previous downloads finish.
- **Watermark-Free Media:** Implements highly robust dual-engines for TikTok (TikWM with `yt-dlp` fallback) and Instagram (SSSInstagram with `yt-dlp` fallback).
- **MP3 & MP4 Separation:** Clean division of output folders under the `downloads/` directory.

## 🛠️ Usage

Simply execute:
```bash
python run.py
```
And paste your link!
To check queue status, type `cola` or `status`.
To quit, type `salir` or `exit`.
