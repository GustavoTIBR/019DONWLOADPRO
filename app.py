import customtkinter as ctk
from tkinter import filedialog
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class MeuDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Meu Downloader")
        self.geometry("580x480")
        self.resizable(False, False)
        self.configure(fg_color="#0f172a")

        # Título
        ctk.CTkLabel(
            self,
            text="MEU DOWNLOADER",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#f1f5f9"
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self,
            text="Cole um link, escolha o formato e salve no computador.",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8"
        ).pack(pady=(0, 25))

        # Card principal
        card = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=12)
        card.pack(padx=30, pady=10, fill="x")

        # Link
        ctk.CTkLabel(card, text="LINK DO CONTEÚDO", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#94a3b8").pack(anchor="w", padx=20, pady=(20, 5))

        link_frame = ctk.CTkFrame(card, fg_color="transparent")
        link_frame.pack(fill="x", padx=20)

        self.link_entry = ctk.CTkEntry(
            link_frame,
            placeholder_text="https://...",
            height=40,
            fg_color="#0f172a",
            border_color="#334155"
        )
        self.link_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            link_frame,
            text="Colar",
            width=80,
            height=40,
            fg_color="#334155",
            hover_color="#475569",
            command=self.colar_link
        ).pack(side="right")

        # Formato
        ctk.CTkLabel(card, text="FORMATO", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#94a3b8").pack(anchor="w", padx=20, pady=(20, 5))

        self.formato = ctk.CTkComboBox(
            card,
            values=[
                "Vídeo MP4 — melhor qualidade",
                "Vídeo MP4 — 720p",
                "Áudio MP3",
                "Áudio M4A"
            ],
            height=40,
            fg_color="#0f172a",
            border_color="#334155",
            button_color="#334155",
            dropdown_fg_color="#1e293b"
        )
        self.formato.set("Vídeo MP4 — melhor qualidade")
        self.formato.pack(fill="x", padx=20)

        # Pasta
        ctk.CTkLabel(card, text="PASTA DE DESTINO", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#94a3b8").pack(anchor="w", padx=20, pady=(20, 5))

        pasta_frame = ctk.CTkFrame(card, fg_color="transparent")
        pasta_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.pasta_entry = ctk.CTkEntry(
            pasta_frame,
            height=40,
            fg_color="#0f172a",
            border_color="#334155"
        )
        self.pasta_entry.insert(0, os.path.join(os.path.expanduser("~"), "Downloads"))
        self.pasta_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            pasta_frame,
            text="Escolher...",
            width=100,
            height=40,
            fg_color="#334155",
            hover_color="#475569",
            command=self.escolher_pasta
        ).pack(side="right")

        # Progresso
        self.progress = ctk.CTkProgressBar(self, height=8, progress_color="#14b8a6")
        self.progress.set(0)
        self.progress.pack(fill="x", padx=30, pady=(25, 8))

        self.status = ctk.CTkLabel(
            self,
            text="Pronto para baixar.",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8"
        )
        self.status.pack()

        # Botão principal
        ctk.CTkButton(
            self,
            text="Baixar agora",
            height=48,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#14b8a6",
            hover_color="#0d9488",
            corner_radius=10,
            command=self.iniciar_download
        ).pack(fill="x", padx=30, pady=25)

    def colar_link(self):
        try:
            texto = self.clipboard_get()
            self.link_entry.delete(0, "end")
            self.link_entry.insert(0, texto)
        except:
            pass

    def escolher_pasta(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.pasta_entry.delete(0, "end")
            self.pasta_entry.insert(0, pasta)

    def iniciar_download(self):
        link = self.link_entry.get().strip()
        if not link:
            self.status.configure(text="Cole um link válido primeiro.")
            return

        self.status.configure(text="Baixando...")
        self.progress.set(0.3)
        # Aqui você coloca a lógica real do yt-dlp / download
        # Exemplo simples:
        # self.after(1000, lambda: self.progress.set(1.0))
        # self.after(1200, lambda: self.status.configure(text="Download concluído!"))

if __name__ == "__main__":
    app = MeuDownloader()
    app.mainloop()
