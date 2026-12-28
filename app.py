import os
import re
import uuid
import threading
from urllib.parse import urlparse

from flask import Flask, render_template, request, jsonify
import yt_dlp

app = Flask(__name__)

# Download location
DOWNLOAD_DIR = os.path.expanduser(
    "~/storage/downloads/UniversalDownloader"
)

if not os.path.isdir(os.path.expanduser("~/storage/downloads")):
    DOWNLOAD_DIR = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Downloads"
    )

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Store download jobs
jobs = {}
jobs_lock = threading.Lock()


def valid_url(url):
    try:
        parsed = urlparse(url)
        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and not parsed.username
            and not parsed.password
        )
    except Exception:
        return False


def progress_hook(job_id):
    def hook(data):
        with jobs_lock:
            if job_id not in jobs:
                return

            if data["status"] == "downloading":
                jobs[job_id].update({
                    "status": "downloading",
                    "progress": data.get("_percent_str", "0%"),
                    "speed": data.get("_speed_str", ""),
                    "eta": data.get("_eta_str", "")
                })

            elif data["status"] == "finished":
                jobs[job_id].update({
                    "status": "processing",
                    "progress": "100%"
                })

    return hook


def download_worker(job_id, url, quality, audio):
    try:
        options = {
            "outtmpl": os.path.join(
                DOWNLOAD_DIR,
                "%(title).150B [%(id)s].%(ext)s"
            ),
            "noplaylist": True,
            "progress_hooks": [progress_hook(job_id)],
            "quiet": True,
            "no_warnings": True,
        }

        if audio:
            options.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }]
            })
        else:
            if quality == "best":
                options["format"] = "bestvideo*+bestaudio/best"
            else:
                options["format"] = (
                    f"bestvideo*[height<={quality}]"
                    f"+bestaudio/"
                    f"best[height<={quality}]/best"
                )

            options["merge_output_format"] = "mp4"

        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        with jobs_lock:
            jobs[job_id].update({
                "status": "completed",
                "progress": "100%",
                "message": "Download completed!"
            })

    except Exception as error:
        with jobs_lock:
            jobs[job_id].update({
                "status": "error",
                "message": str(error)
            })


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/info", methods=["POST"])
def video_info():
    url = request.json.get("url", "").strip()

    if not valid_url(url):
        return jsonify({"error": "Invalid video URL"}), 400

    try:
        options = {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "skip_download": True,
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

        return jsonify({
            "title": info.get("title", "Unknown"),
            "thumbnail": info.get("thumbnail"),
            "duration": info.get("duration"),
            "uploader": info.get("uploader", "Unknown"),
            "site": info.get("extractor_key", "Unknown")
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 400


@app.route("/api/download", methods=["POST"])
def start_download():
    data = request.json or {}

    url = data.get("url", "").strip()
    quality = data.get("quality", "best")
    audio = data.get("audio", False)

    if not valid_url(url):
        return jsonify({"error": "Invalid URL"}), 400

    if quality not in ["best", "1080", "720", "480", "360"]:
        return jsonify({"error": "Invalid quality"}), 400

    if not isinstance(audio, bool):
        return jsonify({"error": "Invalid audio option"}), 400

    job_id = str(uuid.uuid4())

    with jobs_lock:
        jobs[job_id] = {
            "status": "starting",
            "progress": "0%",
            "speed": "",
            "eta": "",
            "message": "Starting download..."
        }

    thread = threading.Thread(
        target=download_worker,
        args=(job_id, url, quality, audio),
        daemon=True
    )

    thread.start()

    return jsonify({
        "job_id": job_id,
        "message": "Download started"
    })


@app.route("/api/status/<job_id>")
def download_status(job_id):
    with jobs_lock:
        job = jobs.get(job_id)

        if not job:
            return jsonify({"error": "Job not found"}), 404

        return jsonify(job)


if __name__ == "__main__":
    print("\n================================")
    print("   UNIVERSAL VIDEO DOWNLOADER")
    print("================================")
    print("Open your browser at:")
    print("http://127.0.0.1:5000")
    print("================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
