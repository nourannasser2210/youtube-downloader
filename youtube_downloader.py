import tkinter as tk
from tkinter import ttk, messagebox
import threading
import yt_dlp
import os
import time

# ----- Create downloads folder -----
os.makedirs("downloads", exist_ok=True)

# ---------- Download Single Video ----------
def download_video(url):
    try:
        start_time = time.time()
        thread_name = threading.current_thread().name
        print(f"Thread {thread_name} started downloading")
        update_status("Downloading video...")

        ydl_opts = {
            'outtmpl': 'downloads/%(title)s.%(ext)s',
            'format': 'best',
            'progress_hooks': [progress_hook],
            'ignoreerrors': True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        end_time = time.time()
        duration = round(end_time - start_time, 2)
        print(f"Thread {thread_name} finished in {duration} seconds")

        progress_bar['value'] = 100
        update_status(f"Finished in {duration} sec")

    except Exception as e:
        update_status("Error occurred")
        messagebox.showerror("Error", str(e))

# ---------- Progress hook for yt_dlp ----------
def progress_hook(d):
    if d['status'] == 'downloading':
        if d.get('total_bytes'):
            percent = d['downloaded_bytes'] / d['total_bytes'] * 100
            progress_bar['value'] = percent
            update_status(f"Downloading: {percent:.1f}%")
    elif d['status'] == 'finished':
        progress_bar['value'] = 100
        update_status("Download finished")

# ---------- Download Playlist ----------
def download_playlist(url):
    try:
        update_status("Fetching playlist...")

        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(url, download=False)

        videos = info['entries']

        threads = []

        for video in videos:

            if video is None:
                continue

            video_url = video['webpage_url']
            title = video.get('title', 'video')

            t = threading.Thread(
                target=download_video,
                args=(video_url,),
                daemon=True
            )

            t.start()
            threads.append(t)

        # wait for all threads
        for t in threads:
            t.join()

        print("\n===== Parallel Execution Summary =====")

        update_status("Playlist finished!")

    except Exception as e:
        messagebox.showerror("Error", str(e))
# ---------- Start Download ----------
def start_download():
    url = url_entry.get().strip()

    if url == "":
        messagebox.showwarning("Warning", "Please enter a YouTube URL")
        return

    progress_bar['value'] = 0

    if mode.get() == "video":
        threading.Thread(target=download_video, args=(url,), daemon=True).start()
    else:
        threading.Thread(target=download_playlist, args=(url,), daemon=True).start()

# ---------- Update UI safely ----------
def update_status(text):
    root.after(0, lambda: status_label.config(text=text))

# ---------- GUI ----------
root = tk.Tk()
root.title("YouTube Downloader")
root.geometry("520x380")
root.config(bg="#1e1e2f")

title = tk.Label(
    root,
    text="YouTube Video Downloader",
    font=("Arial", 18, "bold"),
    bg="#1e1e2f",
    fg="white"
)
title.pack(pady=20)

url_label = tk.Label(
    root,
    text="Paste YouTube URL:",
    font=("Arial", 12),
    bg="#1e1e2f",
    fg="white"
)
url_label.pack()

url_entry = tk.Entry(root, width=55)
url_entry.pack(pady=10)

mode = tk.StringVar(value="video")

video_radio = tk.Radiobutton(
    root,
    text="Single Video",
    variable=mode,
    value="video",
    bg="#1e1e2f",
    fg="white",
    selectcolor="#333"
)
video_radio.pack()

playlist_radio = tk.Radiobutton(
    root,
    text="Playlist",
    variable=mode,
    value="playlist",
    bg="#1e1e2f",
    fg="white",
    selectcolor="#333"
)
playlist_radio.pack()

download_btn = tk.Button(
    root,
    text="Download",
    font=("Arial", 12, "bold"),
    bg="#4CAF50",
    fg="white",
    padx=25,
    pady=6,
    command=start_download
)
download_btn.pack(pady=20)

# progress bar
progress_bar = ttk.Progressbar(
    root,
    orient="horizontal",
    length=300,
    mode="determinate"
)
progress_bar.pack(pady=10)

status_label = tk.Label(
    root,
    text="Waiting...",
    bg="#1e1e2f",
    fg="white"
)
status_label.pack()

root.mainloop()
