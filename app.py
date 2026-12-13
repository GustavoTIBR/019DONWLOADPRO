import os
import sys
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from urllib.parse import urlparse

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

APP_NAME = "Meu Downloader"
DEFAULT_DIR = str(Path.home() / "Downloads")

def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

def get_ffmpeg_location():
    bundled = resource_path("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if os.path.isfile(bundled):
        return bundled
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None

class DownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("690x470")
        self.root.minsize(620, 430)
        self.root.configure(bg="#111827")
        self.events = queue.Queue()
        self.busy = False
        self.folder = tk.StringVar(value=DEFAULT_DIR)
        self.kind = tk.StringVar(value="Vídeo MP4 — melhor qualidade")
        self.url = tk.StringVar()
        self.status = tk.StringVar(value="Pronto para baixar.")
        self.build_ui()
        self.root.after(100, self.process_events)

    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", padding=7)
        style.configure("TButton", padding=8, font=("Segoe UI", 10, "bold"))
        style.configure("Horizontal.TProgressbar", thickness=12)

        outer = tk.Frame(self.root, bg="#111827", padx=26, pady=22)
        outer.pack(fill="both", expand=True)

        tk.Label(outer, text="MEU DOWNLOADER", bg="#111827", fg="#f9fafb",
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(outer, text="Cole um link, escolha o formato e salve no computador.",
                 bg="#111827", fg="#9ca3af", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 22))

        tk.Label(outer, text="LINK DO CONTEÚDO", bg="#111827", fg="#d1d5db",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        urlrow = tk.Frame(outer, bg="#111827")
        urlrow.pack(fill="x", pady=(7, 16))
        self.url_entry = tk.Entry(urlrow, textvariable=self.url, font=("Segoe UI", 11),
                                  bg="#1f2937", fg="#f9fafb", insertbackground="white",
                                  relief="flat", bd=0)
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 8))
        ttk.Button(urlrow, text="Colar", command=self.paste).pack(side="right")

        tk.Label(outer, text="FORMATO", bg="#111827", fg="#d1d5db",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.format_box = ttk.Combobox(
            outer, textvariable=self.kind, state="readonly",
            values=["Vídeo MP4 — melhor qualidade", "Áudio MP3 — 320 kbps",
                    "Áudio M4A — sem conversão quando possível", "Áudio WAV"]
        )
        self.format_box.pack(fill="x", pady=(7, 16), ipady=3)

        tk.Label(outer, text="PASTA DE DESTINO", bg="#111827", fg="#d1d5db",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        folderrow = tk.Frame(outer, bg="#111827")
        folderrow.pack(fill="x", pady=(7, 18))
        tk.Entry(folderrow, textvariable=self.folder, font=("Segoe UI", 10),
                 bg="#1f2937", fg="#f9fafb", insertbackground="white",
                 relief="flat", bd=0).pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 8))
        ttk.Button(folderrow, text="Escolher…", command=self.choose_folder).pack(side="right")

        self.progress = ttk.Progressbar(outer, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(0, 8))
        tk.Label(outer, textvariable=self.status, bg="#111827", fg="#d1d5db",
                 font=("Segoe UI", 9)).pack(anchor="w")

        self.download_btn = tk.Button(
            outer, text="⬇  BAIXAR AGORA", command=self.start_download,
            bg="#7c3aed", fg="white", activebackground="#6d28d9",
            activeforeground="white", relief="flat", bd=0,
            font=("Segoe UI", 12, "bold"), cursor="hand2"
        )
        self.download_btn.pack(fill="x", pady=(18, 12), ipady=11)

        tk.Label(outer,
                 text="Use somente em conteúdos que você tem direito ou autorização para baixar. "
                      "Não remove DRM nem contorna paywalls ou restrições de acesso.",
                 bg="#111827", fg="#6b7280", wraplength=630, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w")

    def paste(self):
        try:
            self.url.set(self.root.clipboard_get().strip())
        except tk.TclError:
            self.status.set("A área de transferência está vazia.")

    def choose_folder(self):
        chosen = filedialog.askdirectory(initialdir=self.folder.get())
        if chosen:
            self.folder.set(chosen)

    def start_download(self):
        if self.busy:
            return
        url = self.url.get().strip()
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            messagebox.showwarning(APP_NAME, "Cole um endereço válido começando com http:// ou https://.")
            return
        if yt_dlp is None:
            messagebox.showerror(APP_NAME, "O componente de download não foi carregado.")
            return
        dest = self.folder.get().strip()
        if not dest or not os.path.isdir(dest):
            messagebox.showwarning(APP_NAME, "Escolha uma pasta de destino existente.")
            return
        self.busy = True
        self.download_btn.configure(state="disabled", text="BAIXANDO…")
        self.progress["value"] = 0
        self.status.set("Conectando ao endereço…")
        threading.Thread(target=self.download_worker, args=(url, dest, self.kind.get()), daemon=True).start()

    def download_worker(self, url, dest, kind):
        ffmpeg = get_ffmpeg_location()
        def hook(data):
            if data.get("status") == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
                done = data.get("downloaded_bytes") or 0
                pct = (done / total * 100) if total else 0
                speed = data.get("_speed_str", "")
                eta = data.get("_eta_str", "")
                self.events.put(("progress", pct, f"Baixando… {pct:.1f}%  {speed}  {eta}"))
            elif data.get("status") == "finished":
                self.events.put(("progress", 100, "Download concluído. Processando arquivo…"))

        opts = {
            "outtmpl": os.path.join(dest, "%(title).180B [%(id)s].%(ext)s"),
            "noplaylist": True,
            "windowsfilenames": True,
            "progress_hooks": [hook],
            "quiet": True,
            "no_warnings": True,
            "ignoreerrors": False,
        }
        if ffmpeg:
            opts["ffmpeg_location"] = ffmpeg

        if kind.startswith("Vídeo"):
            opts.update({
                "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best",
                "merge_output_format": "mp4",
            })
        else:
            codec = "mp3" if "MP3" in kind else ("wav" if "WAV" in kind else "m4a")
            if codec in ("mp3", "wav"):
                if not ffmpeg:
                    self.events.put(("error", "Para converter para MP3/WAV, o FFmpeg precisa estar disponível."))
                    return
                opts["format"] = "bestaudio/best"
                opts["postprocessors"] = [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": codec,
                    "preferredquality": "320" if codec == "mp3" else "0",
                }]
            else:
                opts["format"] = "bestaudio[ext=m4a]/bestaudio"
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            self.events.put(("done", "Arquivo salvo com sucesso na pasta escolhida."))
        except Exception as exc:
            msg = str(exc).strip()
            if len(msg) > 500:
                msg = msg[:500] + "…"
            self.events.put(("error", msg or "Não foi possível concluir o download."))

    def process_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                if event[0] == "progress":
                    self.progress["value"] = max(0, min(100, event[1]))
                    self.status.set(event[2])
                elif event[0] == "done":
                    self.finish()
                    self.progress["value"] = 100
                    self.status.set(event[1])
                    messagebox.showinfo(APP_NAME, event[1])
                elif event[0] == "error":
                    self.finish()
                    self.status.set("Não foi possível concluir.")
                    messagebox.showerror(APP_NAME, event[1])
        except queue.Empty:
            pass
        self.root.after(100, self.process_events)

    def finish(self):
        self.busy = False
        self.download_btn.configure(state="normal", text="⬇  BAIXAR AGORA")

if __name__ == "__main__":
    root = tk.Tk()
    app = DownloaderApp(root)
    root.mainloop()
