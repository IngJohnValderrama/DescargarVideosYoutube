#!/usr/bin/env python3
"""YouTube Video Downloader - GUI Version"""

import threading
from pathlib import Path

import customtkinter as ctk
import yt_dlp
from PIL import Image

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class YouTubeDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Downloader")
        self.geometry("700x500")
        self.resizable(False, False)

        self.video_info = None
        self.resolutions = []

        self._create_widgets()

    def _create_widgets(self):
        # Title
        self.title_label = ctk.CTkLabel(self, text="YouTube Video Downloader", font=("Arial", 24, "bold"))
        self.title_label.pack(pady=(20, 10))

        # URL Frame
        self.url_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.url_frame.pack(fill="x", padx=20, pady=(10, 5))

        self.url_entry = ctk.CTkEntry(self.url_frame, placeholder_text="Pega la URL del video de YouTube", height=40, font=("Arial", 14))
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.info_button = ctk.CTkButton(self.url_frame, text="Buscar", width=80, command=self._on_info_click)
        self.info_button.pack(side="right")

        # Info Frame (hidden initially)
        self.info_frame = ctk.CTkFrame(self, fg_color=("#2a2a2a", "#1a1a1a"))
        self.info_frame.pack(fill="x", padx=20, pady=5)
        self.info_frame.pack_forget()

        self.video_title_label = ctk.CTkLabel(self.info_frame, text="", font=("Arial", 14, "bold"), wraplength=600)
        self.video_title_label.pack(pady=(10, 5))

        self.duration_label = ctk.CTkLabel(self.info_frame, text="", font=("Arial", 12))
        self.duration_label.pack(pady=(0, 10))

        # Resolution Frame
        self.resolution_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.resolution_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(self.resolution_frame, text="Resolución:", font=("Arial", 12)).pack(side="left", padx=(0, 10))

        self.resolution_var = ctk.StringVar(value="best")
        self.resolution_menu = ctk.CTkOptionMenu(self.resolution_frame, values=["best"], variable=self.resolution_var, width=100)
        self.resolution_menu.pack(side="left", padx=(0, 20))

        ctk.CTkLabel(self.resolution_frame, text="Formato:", font=("Arial", 12)).pack(side="left", padx=(0, 10))

        self.format_var = ctk.StringVar(value="mp4")
        self.format_menu = ctk.CTkOptionMenu(self.resolution_frame, values=["mp4", "webm", "mkv", "best"], variable=self.format_var, width=80)
        self.format_menu.pack(side="left", padx=(0, 20))

        self.audio_only_var = ctk.BooleanVar(value=False)
        self.audio_check = ctk.CTkCheckBox(self.resolution_frame, text="Solo Audio (MP3)", variable=self.audio_only_var, command=self._on_audio_only_change)
        self.audio_check.pack(side="left")

        # Directory Frame
        self.dir_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.dir_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(self.dir_frame, text="Guardar en:", font=("Arial", 12)).pack(side="left", padx=(0, 10))

        self.dir_entry = ctk.CTkEntry(self.dir_frame, placeholder_text="Directorio de descarga", height=35)
        self.dir_entry.insert(0, str(Path.home() / "Downloads"))
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.browse_button = ctk.CTkButton(self.dir_frame, text="...", width=40, command=self._browse_directory)
        self.browse_button.pack(side="right")

        # Progress Frame
        self.progress_frame = ctk.CTkFrame(self, fg_color=("#2a2a2a", "#1a1a1a"))
        self.progress_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.progress_label = ctk.CTkLabel(self.progress_frame, text="", font=("Arial", 12))
        self.progress_label.pack(pady=(20, 5))

        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, width=500, height=20)
        self.progress_bar.pack(pady=5)
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(self.progress_frame, text="", font=("Arial", 11))
        self.status_label.pack(pady=(5, 20))

        # Download Button
        self.download_button = ctk.CTkButton(self, text="Descargar", height=45, font=("Arial", 14, "bold"), command=self._on_download_click, state="disabled")
        self.download_button.pack(pady=(5, 20))

    def _on_info_click(self):
        url = self.url_entry.get().strip()
        if not url:
            self._show_error("Por favor ingresa una URL")
            return

        self._set_info_loading(True, "Obteniendo información...")
        thread = threading.Thread(target=self._fetch_video_info, args=(url,))
        thread.start()

    def _fetch_video_info(self, url):
        try:
            ydl_opts = {
                "quiet": True,
                "noplaylist": True,
                "extractor_args": {"youtube": {"player_client": ["default"]}},
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)

            self.video_info = info
            resolutions = self._extract_resolutions(info)
            self._update_ui_after_info(resolutions, info)
        except Exception as e:
            self._update_ui_error(f"Error al obtener info: {e}")

    def _extract_resolutions(self, info):
        resolutions = []
        seen = set()
        for f in info.get("formats", []):
            height = f.get("height")
            if height and height not in seen:
                seen.add(height)
                resolutions.append(height)
        return sorted(resolutions, reverse=True)

    def _update_ui_after_info(self, resolutions, info):
        self.after(0, lambda: self._do_update_ui(resolutions, info))

    def _do_update_ui(self, resolutions, info):
        self._set_info_loading(False)

        if not resolutions:
            self._show_error("No se encontraron resoluciones disponibles")
            return

        self.resolutions = resolutions

        # Show info frame
        self.info_frame.pack(fill="x", padx=20, pady=5)

        # Update video info
        title = info.get("title", "Unknown")
        duration = info.get("duration", 0)
        mins = int(duration // 60)
        secs = int(duration % 60)

        self.video_title_label.configure(text=f"  {title}")
        self.duration_label.configure(text=f"  Duración: {mins}:{secs:02d}")

        # Update resolution menu
        res_options = ["best"] + [f"{r}p" for r in resolutions]
        self.resolution_menu.configure(values=res_options)
        self.resolution_var.set("best")

        # Enable download button
        self.download_button.configure(state="normal")

    def _update_ui_error(self, error_msg):
        self.after(0, lambda: self._do_show_error(error_msg))

    def _do_show_error(self, msg):
        self._set_info_loading(False)
        self._show_error(msg)

    def _show_error(self, message):
        from tkinter import messagebox
        messagebox.showerror("Error", message)

    def _set_info_loading(self, loading, msg=""):
        if loading:
            self.info_button.configure(state="disabled", text="...")
            self.status_label.configure(text=msg)
        else:
            self.info_button.configure(state="normal", text="Buscar")
            self.status_label.configure(text="")

    def _on_audio_only_change(self):
        if self.audio_only_var.get():
            self.resolution_var.set("audio")
            self.resolution_menu.configure(state="disabled")
        else:
            self.resolution_menu.configure(state="normal")

    def _browse_directory(self):
        dir_path = ctk.filedialog.askdirectory()
        if dir_path:
            self.dir_entry.delete(0, "end")
            self.dir_entry.insert(0, dir_path)

    def _on_download_click(self):
        url = self.url_entry.get().strip()
        if not url:
            self._show_error("Por favor ingresa una URL")
            return

        directory = self.dir_entry.get().strip()
        if not directory:
            self._show_error("Por favor selecciona un directorio")
            return

        quality = self.resolution_var.get()
        output_format = self.format_var.get()
        audio_only = self.audio_only_var.get()

        self.download_button.configure(state="disabled")
        self.progress_bar.set(0)
        self.status_label.configure(text="Preparando descarga...")

        thread = threading.Thread(target=self._start_download, args=(url, directory, quality, output_format, audio_only))
        thread.start()

    def _start_download(self, url, directory, quality, output_format, audio_only):
        try:
            output_dir = Path(directory)
            output_dir.mkdir(parents=True, exist_ok=True)

            if audio_only:
                format_spec = "bestaudio/best"
                postprocessors = [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }]
                merge_format = None
            else:
                if quality == "best":
                    format_spec = "bestvideo+bestaudio/best"
                else:
                    height = quality.rstrip("p")
                    format_spec = f"bestvideo[height<={height}]+bestaudio/best"
                postprocessors = []
                merge_format = output_format if output_format != "best" else None

            ydl_opts = {
                "outtmpl": str(output_dir / "%(title)s.%(ext)s"),
                "format": format_spec,
                "merge_output_format": merge_format,
                "postprocessors": postprocessors,
                "extractor_args": {"youtube": {"player_client": ["default"]}},
                "progress_hooks": [self._progress_hook],
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

            self._update_download_complete(filename)
        except Exception as e:
            self._update_download_error(str(e))

    def _progress_hook(self, d):
        if d["status"] == "downloading":
            percent = d.get("percent", 0)
            speed = d.get("speed", 0)
            if speed:
                speed_str = self._format_speed(speed)
                self.after(0, lambda: self._update_progress(percent, f"Descargando... {speed_str}"))
            else:
                self.after(0, lambda: self._update_progress(percent, "Descargando..."))
        elif d["status"] == "finished":
            self.after(0, lambda: self._update_progress(100, "Convirtiendo..."))

    def _format_speed(self, speed):
        if speed > 1024 * 1024:
            return f"{speed / (1024 * 1024):.1f} MB/s"
        elif speed > 1024:
            return f"{speed / 1024:.1f} KB/s"
        return f"{speed:.0f} B/s"

    def _update_progress(self, percent, status):
        self.progress_bar.set(percent / 100)
        self.status_label.configure(text=status)

    def _update_download_complete(self, filename):
        self.after(0, lambda: self._do_download_complete(filename))

    def _do_download_complete(self, filename):
        self.progress_bar.set(1.0)
        self.status_label.configure(text=f"¡Descarga completa!\n{filename}")
        self.download_button.configure(state="normal")
        from tkinter import messagebox
        messagebox.showinfo("Completado", f"Video guardado en:\n{filename}")

    def _update_download_error(self, error_msg):
        self.after(0, lambda: self._do_download_error(error_msg))

    def _do_download_error(self, msg):
        self.status_label.configure(text=f"Error: {msg}")
        self.download_button.configure(state="normal")
        from tkinter import messagebox
        messagebox.showerror("Error", msg)


if __name__ == "__main__":
    app = YouTubeDownloaderApp()
    app.mainloop()