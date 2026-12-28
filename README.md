# Universal Video Downloader

A local web app for downloading video or audio from a URL. It uses **Python**, **Flask**, and **yt-dlp**. **FFmpeg** is required for tasks such as merging separate video and audio streams and extracting audio as MP3.

## Features

- Enter a video URL and view available video details.
- Download video in the best available quality or choose a quality limit: 1080p, 720p, 480p, or 360p.
- Extract audio as an MP3 file.
- Track download status and progress.

Supported sites and formats depend on yt-dlp and the source website. Use this app only for content you own or are authorized to download, and follow the source site's terms and applicable laws. It is not intended to bypass DRM or access controls.

## Requirements

- Python
- Flask
- yt-dlp
- FFmpeg installed and available on your system's `PATH`

## Installation

Clone the repository and move into the project directory:

```bash
git clone https://github.com/youngcoder71/url-video-downloader.git
cd url-video-downloader
```

Optional but recommended: create and activate a virtual environment.
```bash
python -m venv .venv
```

Linux or macOS:
```bash
source .venv/bin/activate
```

Windows:
```bash
.venv\Scripts\Activate.ps1
```

Install the Python packages:
```python
python -m pip install Flask yt-dlp
```

Install FFmpeg using your operating system's package manager or the instructions at ffmpeg.org. Check that it is available:

```bash
ffmpeg -version
```

Run
Start the application:
```
python app.py
```

Then visit http://127.0.0.1:5000 in your browser. The app is configured for local use; avoid exposing it directly to the public internet.

Download location


The app saves downloads to ~/storage/downloads/UniversalDownloader when ~/storage/downloads exists. Otherwise, it creates and uses a Downloads directory alongside app.py.

