"""The window. You should not need to edit this file: inputs and the job live in job.py."""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from contextlib import redirect_stderr, redirect_stdout
from tkinter import filedialog, messagebox, scrolledtext, ttk

from job import APP_TITLE, FIELDS, WINDOW_SIZE, run_job
from kit_core import QueueWriter, collect_values, validate_fields


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        validate_fields(FIELDS)
        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(560, 400)
        self.vars: dict[str, tk.Variable] = {}
        self.q: "queue.Queue[str]" = queue.Queue()
        self.worker: threading.Thread | None = None
        self._build()
        self.after(100, self._drain)

    def _build(self):
        form = ttk.Frame(self, padding=12)
        form.pack(fill="x")
        for row, (key, label, kind, default) in enumerate(FIELDS):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=3)
            if kind == "bool":
                var = tk.BooleanVar(value=bool(default))
                ttk.Checkbutton(form, variable=var).grid(row=row, column=1, sticky="w")
            else:
                var = tk.StringVar(value=str(default))
                ttk.Entry(form, textvariable=var, width=60).grid(row=row, column=1, sticky="ew", padx=(8, 4))
                if kind in ("file", "save", "folder"):
                    ttk.Button(form, text="Browse…", command=lambda v=var, k=kind: self._browse(v, k)).grid(row=row, column=2)
            self.vars[key] = var
        form.columnconfigure(1, weight=1)

        bar = ttk.Frame(self, padding=(12, 0, 12, 6))
        bar.pack(fill="x")
        self.run_btn = ttk.Button(bar, text="Run", command=self.start)
        self.run_btn.pack(side="left")
        ttk.Button(bar, text="Clear log", command=lambda: self.log_box.delete("1.0", "end")).pack(side="left", padx=6)
        self.progress = ttk.Progressbar(bar, mode="indeterminate", length=160)
        self.progress.pack(side="right")

        self.log_box = scrolledtext.ScrolledText(self, height=16, wrap="word", font=("Consolas", 10))
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0, 6))

        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status, anchor="w", relief="sunken", padding=(8, 3)).pack(fill="x", side="bottom")

    def _browse(self, var: tk.StringVar, kind: str):
        if kind == "file":
            path = filedialog.askopenfilename()
        elif kind == "save":
            path = filedialog.asksaveasfilename(defaultextension=".csv")
        else:
            path = filedialog.askdirectory()
        if path:
            var.set(path)

    def log(self, text: str):
        self.q.put(text.rstrip("\n") + "\n")

    def _drain(self):
        try:
            while True:
                self.log_box.insert("end", self.q.get_nowait())
                self.log_box.see("end")
        except queue.Empty:
            pass
        self.after(100, self._drain)

    def start(self):
        if self.worker and self.worker.is_alive():
            return
        try:
            values = collect_values(FIELDS, lambda key: self.vars[key].get())
        except ValueError as e:
            messagebox.showerror(APP_TITLE, f"Check the inputs. {e}")
            return
        self.run_btn.state(["disabled"])
        self.progress.start(12)
        self.status.set("Running…")
        self.worker = threading.Thread(target=self._work, args=(values,), daemon=True)
        self.worker.start()

    def _work(self, values: dict):
        writer = QueueWriter(self.q)
        try:
            with redirect_stdout(writer), redirect_stderr(writer):
                run_job(values, self.log)
            self.after(0, self._finished, None)
        except Exception as e:  # shown to the user, never swallowed
            self.after(0, self._finished, e)

    def _finished(self, error):
        self.progress.stop()
        self.run_btn.state(["!disabled"])
        if error is None:
            self.status.set("Done")
        else:
            self.status.set(f"Error: {error}")
            self.log(f"ERROR: {error!r}")
            messagebox.showerror(APP_TITLE, str(error))


if __name__ == "__main__":
    App().mainloop()
