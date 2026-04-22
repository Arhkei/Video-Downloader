import os
import sys
import time
import yt_dlp

IS_ANDROID = hasattr(sys, "getandroidapilevel")

def _download_dir():
    if IS_ANDROID:
        for candidate in ("/storage/emulated/0/Download", "/sdcard/Download"):
            try:
                os.makedirs(candidate, exist_ok=True)
                test = os.path.join(candidate, ".flet_write_test")
                with open(test, "w") as f:
                    f.write("")
                os.remove(test)
                return candidate
            except (OSError, PermissionError):
                continue
        base = os.environ.get("FLET_APP_STORAGE_DATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(base, exist_ok=True)
    return base

def download_url(url, progress_callback):
    last_pct = -1
    last_time = 0.0
    final_path = {"value": None}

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
            fn = d.get("filename") or d.get("info_dict", {}).get("_filename")
            if fn:
                final_path["value"] = fn
            progress_callback(1.0)

    outtmpl = os.path.join(_download_dir(), '%(title)s.%(ext)s')

    if IS_ANDROID:
        ydl_opts = {
            'format': 'best[ext=mp4][acodec!=none][vcodec!=none]/best[acodec!=none][vcodec!=none]',
            'outtmpl': outtmpl,
            'progress_hooks': [download_hook],
        }
    else:
        ydl_opts = {
            'format': 'bv*+ba/b',
            'merge_output_format': 'mp4',
            'outtmpl': outtmpl,
            'progress_hooks': [download_hook],
        }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return final_path["value"]