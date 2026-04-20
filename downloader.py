import sys
import time
import yt_dlp

IS_ANDROID = hasattr(sys, "getandroidapilevel")

def download_url(url, progress_callback):
    last_pct = -1
    last_time = 0.0

    def download_hook(d):
        nonlocal last_pct, last_time
        if d["status"] == "downloading":
            downloaded_bytes = d.get("downloaded_bytes", 0)
            total_bytes = d.get("total_bytes") or d.get("total_bytes_estimate")

            if total_bytes:
                percentage = downloaded_bytes / total_bytes
                pct_int = int(percentage * 100)
                now = time.monotonic()
                if pct_int != last_pct and now - last_time >= 0.1:
                    last_pct = pct_int
                    last_time = now
                    progress_callback(percentage)
        elif d["status"] == "finished":
            progress_callback(1.0)

    if IS_ANDROID:
        ydl_opts = {
            'format': 'best[ext=mp4][acodec!=none][vcodec!=none]/best[acodec!=none][vcodec!=none]',
            'progress_hooks': [download_hook],
        }
    else:
        ydl_opts = {
            'format': 'bv*+ba/b',
            'merge_output_format': 'mp4',
            'progress_hooks': [download_hook],
        }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])