# ui.py
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import whisper


class TranscriberUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Transcriber")
        self.root.geometry("900x650")
        self.root.minsize(800, 550)

        self.video_path = tk.StringVar()
        self.model_name = tk.StringVar(value="base")
        self.status = tk.StringVar(value="Ready")
        self.progress = tk.DoubleVar(value=0)

        self.model = None
        self.stop_requested = False
        self.worker_thread = None

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#f5f7fb")
        style.configure("Top.TFrame", background="#1f2937")
        style.configure("Title.TLabel", background="#1f2937", foreground="white", font=("Segoe UI", 18, "bold"))
        style.configure("Sub.TLabel", background="#1f2937", foreground="#d1d5db", font=("Segoe UI", 10))
        style.configure("TLabel", background="#f5f7fb", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 11), padding=(14, 10))
        style.configure("Big.TButton", font=("Segoe UI", 11, "bold"), padding=(18, 12))
        style.configure("Danger.TButton", font=("Segoe UI", 11, "bold"), padding=(18, 12))
        style.configure("TEntry", padding=8)
        style.configure("Horizontal.TProgressbar", thickness=18)

    def _build_ui(self):
        top = ttk.Frame(self.root, style="Top.TFrame", padding=(20, 18))
        top.pack(fill="x")

        ttk.Label(top, text="Video Transcriber", style="Title.TLabel").pack(anchor="w")
        ttk.Label(top, text="Transcribe video files with Whisper", style="Sub.TLabel").pack(anchor="w", pady=(4, 0))

        main = ttk.Frame(self.root, padding=20)
        main.pack(fill="both", expand=True)

        file_card = ttk.Frame(main, padding=16, relief="ridge")
        file_card.pack(fill="x", pady=(0, 16))

        ttk.Label(file_card, text="Video file").pack(anchor="w")
        path_row = ttk.Frame(file_card)
        path_row.pack(fill="x", pady=(8, 0))

        self.path_entry = ttk.Entry(path_row, textvariable=self.video_path)
        self.path_entry.pack(side="left", fill="x", expand=True)

        ttk.Button(path_row, text="Browse", command=self.browse_file).pack(side="left", padx=(10, 0))

        options_card = ttk.Frame(main, padding=16, relief="ridge")
        options_card.pack(fill="x", pady=(0, 16))

        ttk.Label(options_card, text="Model").grid(row=0, column=0, sticky="w")
        model_box = ttk.Combobox(
            options_card,
            textvariable=self.model_name,
            values=["tiny", "base", "small", "medium", "large"],
            state="readonly",
            width=15
        )
        model_box.grid(row=1, column=0, sticky="w", pady=(8, 0))

        self.start_btn = ttk.Button(options_card, text="Start Transcription", style="Big.TButton", command=self.start_transcription)
        self.start_btn.grid(row=1, column=1, padx=(20, 0), sticky="w")

        self.stop_btn = ttk.Button(options_card, text="Stop", style="Danger.TButton", command=self.stop_transcription)
        self.stop_btn.grid(row=1, column=2, padx=(10, 0), sticky="w")

        progress_card = ttk.Frame(main, padding=16, relief="ridge")
        progress_card.pack(fill="x", pady=(0, 16))

        ttk.Label(progress_card, text="Progress").pack(anchor="w")
        self.progress_bar = ttk.Progressbar(progress_card, variable=self.progress, maximum=100, mode="determinate")
        self.progress_bar.pack(fill="x", pady=(8, 6))

        self.progress_label = ttk.Label(progress_card, text="0%")
        self.progress_label.pack(anchor="w")

        log_card = ttk.Frame(main, padding=16, relief="ridge")
        log_card.pack(fill="both", expand=True)

        header = ttk.Frame(log_card)
        header.pack(fill="x")

        ttk.Label(header, text="Transcript").pack(side="left")
        ttk.Button(header, text="Save As...", command=self.save_output).pack(side="right")

        text_frame = ttk.Frame(log_card)
        text_frame.pack(fill="both", expand=True, pady=(10, 0))

        self.output_text = tk.Text(
            text_frame,
            wrap="word",
            font=("Segoe UI", 11),
            bg="white",
            fg="#111827",
            insertbackground="#111827",
            relief="flat",
            padx=12,
            pady=12
        )
        self.output_text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.output_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.output_text.config(yscrollcommand=scrollbar.set)

        bottom = ttk.Frame(main, padding=(0, 10))
        bottom.pack(fill="x")
        ttk.Label(bottom, textvariable=self.status).pack(anchor="w")

        self.stop_btn.config(state="disabled")

    def browse_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Video files", "*.mp4 *.mkv *.mov *.avi"), ("All files", "*.*")]
        )
        if path:
            self.video_path.set(path)

    def start_transcription(self):
        path = self.video_path.get().strip()
        if not path or not os.path.isfile(path):
            messagebox.showerror("Error", "Choose a valid video file.")
            return

        self.stop_requested = False
        self.output_text.delete("1.0", tk.END)
        self.status.set("Loading model...")
        self._set_progress(0)

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        self.worker_thread = threading.Thread(target=self._worker, args=(path,), daemon=True)
        self.worker_thread.start()

    def stop_transcription(self):
        self.stop_requested = True
        self.status.set("Stopping...")

    def _worker(self, path):
        try:
            model_name = self.model_name.get()
            if self.model is None or getattr(self.model, "name", None) != model_name:
                self.root.after(0, lambda: self.status.set(f"Loading model: {model_name}"))
                self.model = whisper.load_model(model_name)
                self.model.name = model_name

            if self.stop_requested:
                self._finish_stopped()
                return

            self.root.after(0, lambda: self.status.set("Transcribing..."))
            self.root.after(0, lambda: self._set_progress(25))

            if self.stop_requested:
                self._finish_stopped()
                return

            result = self.model.transcribe(path, fp16=False)

            if self.stop_requested:
                self._finish_stopped()
                return

            text = result["text"].strip()
            self.root.after(0, lambda: self._set_progress(95))

            def finish():
                if not self.stop_requested:
                    self.output_text.insert(tk.END, text)
                    self.status.set("Done")
                    self._set_progress(100)
                self.start_btn.config(state="normal")
                self.stop_btn.config(state="disabled")

            self.root.after(0, finish)

        except Exception as e:
            def fail():
                messagebox.showerror("Error", str(e))
                self.status.set("Error")
                self.start_btn.config(state="normal")
                self.stop_btn.config(state="disabled")
                self._set_progress(0)

            self.root.after(0, fail)

    def _finish_stopped(self):
        def done():
            self.status.set("Stopped")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self._set_progress(0)

        self.root.after(0, done)

    def _set_progress(self, value):
        self.progress.set(value)
        self.progress_label.config(text=f"{int(value)}%")

    def save_output(self):
        text = self.output_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showinfo("Info", "Nothing to save yet.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")]
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            messagebox.showinfo("Saved", f"Saved to {path}")
