import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
import whisper


class TranscriberUI:
    """Modern CustomTkinter interface for local Whisper transcription."""

    COLORS = {
        "bg": "#0B1120",
        "sidebar": "#101827",
        "panel": "#151F30",
        "panel_alt": "#1B293D",
        "border": "#26364D",
        "text": "#F3F6FC",
        "muted": "#94A3B8",
        "accent": "#5B8CFF",
        "accent_hover": "#4778E8",
        "success": "#35C98A",
        "danger": "#F87171",
    }

    AUDIO_VIDEO_TYPES = [
        ("Media files", "*.mp3 *.wav *.m4a *.flac *.ogg *.wma *.aac *.mp4 *.mkv *.mov *.avi *.webm"),
        ("Audio files", "*.mp3 *.wav *.m4a *.flac *.ogg *.wma *.aac"),
        ("Video files", "*.mp4 *.mkv *.mov *.avi *.webm"),
        ("All files", "*.*"),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("Transcribition")
        self.root.geometry("1120x760")
        self.root.minsize(900, 650)
        self.root.configure(bg=self.COLORS["bg"])

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.file_path = tk.StringVar()
        self.model_name = tk.StringVar(value="base")
        self.language = tk.StringVar(value="Автоопределение")
        self.status = tk.StringVar(value="Готово к работе")
        self.progress = tk.DoubleVar(value=0)

        self.model = None
        self.loaded_model_name = None
        self.stop_requested = False
        self.worker_thread = None
        self._busy = False
        self._current_page = "transcription"

        self._build_ui()
        self._set_busy(False)

    def _build_ui(self):
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        self.sidebar = ctk.CTkFrame(
            self.root, width=220, corner_radius=0,
            fg_color=self.COLORS["sidebar"]
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(28, 34))

        ctk.CTkLabel(
            brand, text="◈", font=ctk.CTkFont(size=30, weight="bold"),
            text_color=self.COLORS["accent"]
        ).pack(side="left", padx=(0, 10))
        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left")
        ctk.CTkLabel(
            brand_text, text="Transcribition",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand_text, text="LOCAL SPEECH TO TEXT",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=self.COLORS["muted"]
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkLabel(
            self.sidebar, text="РАБОЧЕЕ ПРОСТРАНСТВО",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#64748B"
        ).pack(anchor="w", padx=22, pady=(0, 10))

        self.nav_transcription = self._nav_button(
            "◉   Транскрибация", "transcription"
        )
        self.nav_history = self._nav_button(
            "◷   История", "history"
        )
        self.nav_settings = self._nav_button(
            "⚙   Настройки", "settings"
        )

        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        info_card = ctk.CTkFrame(
            self.sidebar, fg_color=self.COLORS["panel"],
            corner_radius=14, border_width=1,
            border_color=self.COLORS["border"]
        )
        info_card.pack(fill="x", padx=14, pady=18)
        ctk.CTkLabel(
            info_card, text="●  ЛОКАЛЬНАЯ ОБРАБОТКА",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=self.COLORS["success"]
        ).pack(anchor="w", padx=13, pady=(13, 5))
        ctk.CTkLabel(
            info_card, text="Аудиофайлы обрабатываются\nна вашем компьютере.",
            justify="left", font=ctk.CTkFont(size=11),
            text_color=self.COLORS["muted"]
        ).pack(anchor="w", padx=13, pady=(0, 13))

        ctk.CTkLabel(
            self.sidebar, text="WHISPER • DESKTOP",
            font=ctk.CTkFont(size=10),
            text_color="#64748B"
        ).pack(anchor="w", padx=22, pady=(0, 20))

        self.content = ctk.CTkFrame(
            self.root, fg_color=self.COLORS["bg"], corner_radius=0
        )
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(1, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.header = ctk.CTkFrame(self.content, fg_color="transparent")
        self.header.grid(row=0, column=0, sticky="ew", padx=34, pady=(28, 12))
        self.header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            self.header, text="Транскрибация",
            font=ctk.CTkFont(size=27, weight="bold"),
            text_color=self.COLORS["text"]
        )
        self.page_title.grid(row=0, column=0, sticky="w")
        self.page_subtitle = ctk.CTkLabel(
            self.header, text="Преобразуйте аудио и видео в текст локально",
            font=ctk.CTkFont(size=12),
            text_color=self.COLORS["muted"]
        )
        self.page_subtitle.grid(row=1, column=0, sticky="w", pady=(5, 0))

        self.page_container = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        self.page_container.grid(row=1, column=0, sticky="nsew", padx=34, pady=(8, 28))
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

        self._show_transcription_page()

    def _nav_button(self, text, page):
        button = ctk.CTkButton(
            self.sidebar, text=text, anchor="w", height=42,
            corner_radius=10, fg_color="transparent",
            hover_color=self.COLORS["panel_alt"],
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=13),
            command=lambda: self._show_page(page)
        )
        button.pack(fill="x", padx=12, pady=3)
        return button

    def _set_active_nav(self, page):
        buttons = {
            "transcription": self.nav_transcription,
            "history": self.nav_history,
            "settings": self.nav_settings,
        }
        for key, button in buttons.items():
            active = key == page
            button.configure(
                fg_color=self.COLORS["panel_alt"] if active else "transparent",
                text_color=self.COLORS["text"] if active else self.COLORS["muted"]
            )

    def _clear_page(self):
        for child in self.page_container.winfo_children():
            child.destroy()

    def _show_page(self, page):
        if self._busy and page != "transcription":
            messagebox.showinfo(
                "Идёт обработка",
                "Дождитесь завершения транскрибации или остановите её."
            )
            return
        self._current_page = page
        self._set_active_nav(page)
        self._clear_page()

        if page == "transcription":
            self.page_title.configure(text="Транскрибация")
            self.page_subtitle.configure(
                text="Преобразуйте аудио и видео в текст локально"
            )
            self._show_transcription_page()
        elif page == "history":
            self.page_title.configure(text="История")
            self.page_subtitle.configure(
                text="Результаты текущего сеанса работы"
            )
            self._show_history_page()
        else:
            self.page_title.configure(text="Настройки")
            self.page_subtitle.configure(
                text="Параметры распознавания речи"
            )
            self._show_settings_page()

    def _card(self, parent, **kwargs):
        return ctk.CTkFrame(
            parent, fg_color=self.COLORS["panel"],
            corner_radius=16, border_width=1,
            border_color=self.COLORS["border"], **kwargs
        )

    def _show_transcription_page(self):
        page = ctk.CTkScrollableFrame(
            self.page_container, fg_color="transparent",
            corner_radius=0
        )
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        file_card = self._card(page)
        file_card.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(
            file_card, text="Исходный файл",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(18, 3))
        ctk.CTkLabel(
            file_card, text="Выберите аудио- или видеофайл для распознавания",
            font=ctk.CTkFont(size=11), text_color=self.COLORS["muted"]
        ).pack(anchor="w", padx=20, pady=(0, 13))

        drop_area = ctk.CTkFrame(
            file_card, fg_color=self.COLORS["panel_alt"],
            corner_radius=12, border_width=1,
            border_color="#344761"
        )
        drop_area.pack(fill="x", padx=18, pady=(0, 18))
        ctk.CTkLabel(
            drop_area, text="＋",
            font=ctk.CTkFont(size=30, weight="normal"),
            text_color=self.COLORS["accent"]
        ).pack(pady=(13, 0))
        ctk.CTkLabel(
            drop_area, text="Выберите файл на компьютере",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(pady=(1, 3))
        ctk.CTkLabel(
            drop_area, text="MP3, WAV, M4A, FLAC, OGG, MP4, MKV, MOV и другие",
            font=ctk.CTkFont(size=10), text_color=self.COLORS["muted"]
        ).pack(pady=(0, 10))
        self.file_button = ctk.CTkButton(
            drop_area, text="Обзор файлов", width=150, height=34,
            corner_radius=9, command=self.browse_file
        )
        self.file_button.pack(pady=(0, 13))

        selected = ctk.CTkFrame(file_card, fg_color="transparent")
        selected.pack(fill="x", padx=20, pady=(0, 17))
        ctk.CTkLabel(
            selected, text="Выбранный файл",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=self.COLORS["muted"]
        ).pack(anchor="w")
        self.file_name_label = ctk.CTkLabel(
            selected, text="Файл не выбран",
            font=ctk.CTkFont(size=12),
            text_color=self.COLORS["text"], anchor="w"
        )
        self.file_name_label.pack(fill="x", pady=(4, 0))

        options = self._card(page)
        options.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(
            options, text="Параметры распознавания",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(18, 14))

        fields = ctk.CTkFrame(options, fg_color="transparent")
        fields.pack(fill="x", padx=20, pady=(0, 18))
        fields.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            fields, text="Модель Whisper",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.COLORS["muted"]
        ).grid(row=0, column=0, sticky="w", padx=(0, 12))
        self.model_menu = ctk.CTkOptionMenu(
            fields, variable=self.model_name,
            values=["tiny", "base", "small", "medium", "large"],
            height=36, corner_radius=9, fg_color=self.COLORS["panel_alt"],
            button_color=self.COLORS["accent"],
            button_hover_color=self.COLORS["accent_hover"],
            dropdown_fg_color=self.COLORS["panel"],
            text_color=self.COLORS["text"]
        )
        self.model_menu.grid(row=1, column=0, sticky="ew", padx=(0, 12), pady=(7, 0))

        ctk.CTkLabel(
            fields, text="Язык аудио",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.COLORS["muted"]
        ).grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.language_menu = ctk.CTkOptionMenu(
            fields, variable=self.language,
            values=["Автоопределение", "Русский", "English", "Deutsch", "Français", "Español"],
            height=36, corner_radius=9, fg_color=self.COLORS["panel_alt"],
            button_color=self.COLORS["accent"],
            button_hover_color=self.COLORS["accent_hover"],
            dropdown_fg_color=self.COLORS["panel"],
            text_color=self.COLORS["text"]
        )
        self.language_menu.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=(7, 0))

        actions = ctk.CTkFrame(options, fg_color="transparent")
        actions.pack(fill="x", padx=20, pady=(0, 18))
        self.start_btn = ctk.CTkButton(
            actions, text="▶  Начать транскрибацию",
            height=42, corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.start_transcription
        )
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.stop_btn = ctk.CTkButton(
            actions, text="Остановить", width=120, height=42,
            corner_radius=10, fg_color="#3A2630",
            hover_color="#58303B", text_color="#FCA5A5",
            command=self.stop_transcription
        )
        self.stop_btn.pack(side="left")

        progress_card = self._card(page)
        progress_card.pack(fill="x", pady=(0, 16))
        progress_head = ctk.CTkFrame(progress_card, fg_color="transparent")
        progress_head.pack(fill="x", padx=20, pady=(17, 7))
        ctk.CTkLabel(
            progress_head, text="Выполнение",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(side="left")
        self.progress_label = ctk.CTkLabel(
            progress_head, text="0%",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.COLORS["accent"]
        )
        self.progress_label.pack(side="right")
        self.progress_bar = ctk.CTkProgressBar(
            progress_card, height=9, corner_radius=8,
            progress_color=self.COLORS["accent"],
            fg_color=self.COLORS["panel_alt"]
        )
        self.progress_bar.pack(fill="x", padx=20, pady=(0, 8))
        self.progress_bar.set(0)
        self.status_label = ctk.CTkLabel(
            progress_card, textvariable=self.status,
            font=ctk.CTkFont(size=11), text_color=self.COLORS["muted"]
        )
        self.status_label.pack(anchor="w", padx=20, pady=(0, 16))

        result_card = self._card(page)
        result_card.pack(fill="both", expand=True)
        result_head = ctk.CTkFrame(result_card, fg_color="transparent")
        result_head.pack(fill="x", padx=20, pady=(17, 10))
        ctk.CTkLabel(
            result_head, text="Результат транскрибации",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(side="left")
        self.save_btn = ctk.CTkButton(
            result_head, text="Экспорт TXT", width=110, height=30,
            corner_radius=8, fg_color=self.COLORS["panel_alt"],
            hover_color="#2A3A52", command=self.save_output
        )
        self.save_btn.pack(side="right")
        self.output_text = ctk.CTkTextbox(
            result_card, height=170, corner_radius=10,
            fg_color="#0F1827", text_color=self.COLORS["text"],
            border_width=1, border_color=self.COLORS["border"],
            font=ctk.CTkFont(family="Segoe UI", size=12),
            wrap="word"
        )
        self.output_text.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        self._refresh_selected_file()

    def _show_history_page(self):
        card = self._card(self.page_container)
        card.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(
            card, text="История появится здесь после обработки файлов.",
            font=ctk.CTkFont(size=13), text_color=self.COLORS["muted"]
        ).pack(anchor="w", padx=22, pady=24)
        ctk.CTkLabel(
            card, text="Пока история хранится только в течение текущего сеанса.",
            font=ctk.CTkFont(size=11), text_color="#64748B"
        ).pack(anchor="w", padx=22, pady=(0, 20))

    def _show_settings_page(self):
        card = self._card(self.page_container)
        card.grid(row=0, column=0, sticky="new")
        ctk.CTkLabel(
            card, text="Настройки распознавания",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=22, pady=(20, 8))
        ctk.CTkLabel(
            card,
            text=(
                "Модель и язык можно выбирать на экране транскрибации.\n\n"
                "Whisper выполняет распознавание локально. При первом запуске "
                "выбранная модель может быть загружена из интернета.\n\n"
                "Для обработки аудио и видео в Windows установите FFmpeg "
                "и добавьте его в системный PATH."
            ),
            justify="left", wraplength=650,
            font=ctk.CTkFont(size=12),
            text_color=self.COLORS["muted"]
        ).pack(anchor="w", padx=22, pady=(0, 22))

    def _refresh_selected_file(self):
        if hasattr(self, "file_name_label"):
            path = self.file_path.get().strip()
            self.file_name_label.configure(
                text=os.path.basename(path) if path else "Файл не выбран"
            )

    def browse_file(self):
        path = filedialog.askopenfilename(
            title="Выберите аудио- или видеофайл",
            filetypes=self.AUDIO_VIDEO_TYPES
        )
        if path:
            self.file_path.set(path)
            self._refresh_selected_file()

    def start_transcription(self):
        path = self.file_path.get().strip()
        if not path or not os.path.isfile(path):
            messagebox.showerror("Файл не выбран", "Выберите существующий аудио- или видеофайл.")
            return
        if self._busy:
            return

        selected_model = self.model_name.get()
        selected_language = self.language.get()
        language_code = {
            "Русский": "ru",
            "English": "en",
            "Deutsch": "de",
            "Français": "fr",
            "Español": "es",
        }.get(selected_language)

        self.stop_requested = False
        self.output_text.delete("1.0", "end")
        self.status.set("Подготовка к распознаванию…")
        self._set_progress(0)
        self._set_busy(True)

        self.worker_thread = threading.Thread(
            target=self._worker,
            args=(path, selected_model, language_code),
            daemon=True
        )
        self.worker_thread.start()

    def stop_transcription(self):
        if self._busy:
            self.stop_requested = True
            self.status.set("Остановка после текущего этапа…")
            self.stop_btn.configure(state="disabled")

    def _worker(self, path, model_name, language_code):
        try:
            if self.model is None or self.loaded_model_name != model_name:
                self.root.after(0, lambda: self.status.set(f"Загрузка модели {model_name}…"))
                model = whisper.load_model(model_name)
                self.model = model
                self.loaded_model_name = model_name

            if self.stop_requested:
                self.root.after(0, self._finish_stopped)
                return

            self.root.after(0, lambda: self.status.set("Распознавание аудио…"))
            self.root.after(0, lambda: self._set_progress(0.08))

            options = {"fp16": False}
            if language_code:
                options["language"] = language_code

            result = self.model.transcribe(path, **options)
            if self.stop_requested:
                self.root.after(0, self._finish_stopped)
                return

            text = result.get("text", "").strip()
            self.root.after(0, lambda: self._finish_success(text))

        except Exception as exc:
            error_text = str(exc)
            self.root.after(0, lambda message=error_text: self._finish_error(message))

    def _finish_success(self, text):
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", text)
        self._set_progress(1)
        self.status.set("Транскрибация завершена")
        self._set_busy(False)

    def _finish_error(self, error_text):
        messagebox.showerror("Ошибка транскрибации", error_text)
        self.status.set("Ошибка при обработке файла")
        self._set_progress(0)
        self._set_busy(False)

    def _finish_stopped(self):
        self.status.set("Обработка остановлена")
        self._set_progress(0)
        self._set_busy(False)

    def _set_progress(self, value):
        value = max(0.0, min(1.0, float(value)))
        if hasattr(self, "progress_bar"):
            self.progress_bar.set(value)
        if hasattr(self, "progress_label"):
            self.progress_label.configure(text=f"{int(value * 100)}%")

    def _set_busy(self, busy):
        self._busy = busy
        if hasattr(self, "start_btn"):
            self.start_btn.configure(state="disabled" if busy else "normal")
        if hasattr(self, "stop_btn"):
            self.stop_btn.configure(state="normal" if busy else "disabled")
        if hasattr(self, "file_button"):
            self.file_button.configure(state="disabled" if busy else "normal")
        if hasattr(self, "model_menu"):
            self.model_menu.configure(state="disabled" if busy else "normal")
        if hasattr(self, "language_menu"):
            self.language_menu.configure(state="disabled" if busy else "normal")

    def save_output(self):
        text = self.output_text.get("1.0", tk.END).strip()

        if not text:
            messagebox.showinfo("Info", "Nothing to save yet.")
            return

        video_path = self.file_path.get().strip()

        if not video_path or not os.path.isfile(video_path):
            messagebox.showerror("Error", "Video file not found.")
            return

        # TXT будет сохранён в той же папке и с тем же именем, что и видео
        output_path = os.path.splitext(video_path)[0] + ".txt"

        if os.path.exists(output_path):
            overwrite = messagebox.askyesno(
                "File exists",
                f"{os.path.basename(output_path)} already exists. Overwrite?"
            )
            if not overwrite:
                return

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(text)

            messagebox.showinfo(
                "Saved",
                f"Transcript saved successfully:\n{output_path}"
            )

        except Exception as e:
            messagebox.showerror("Save error", str(e))
