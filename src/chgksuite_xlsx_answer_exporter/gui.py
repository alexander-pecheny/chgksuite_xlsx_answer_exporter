from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from chgksuite_xlsx_answer_exporter.exporter import export_answers
from chgksuite_xlsx_answer_exporter.version import __version__


class App:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title(f"Экспорт ответов в XLSX v{__version__}")
        self.root.minsize(620, 140)

        self.path_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self._build_ui()
        self.root.eval("tk::PlaceWindow . center")

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)

        choose_button = ttk.Button(frame, text="Выбрать файл", command=self.choose_file)
        choose_button.grid(row=0, column=0, padx=(0, 8), pady=(0, 12), sticky="w")

        path_entry = ttk.Entry(frame, textvariable=self.path_var)
        path_entry.grid(row=0, column=1, pady=(0, 12), sticky="ew")

        run_button = ttk.Button(frame, text="Запустить", command=self.run_export)
        run_button.grid(row=1, column=0, padx=(0, 8), sticky="w")
        self.run_button = run_button

        status_label = ttk.Label(frame, textvariable=self.status_var)
        status_label.grid(row=1, column=1, sticky="w")

    def choose_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Выберите 4s файл",
            filetypes=[
                ("chgksuite files", "*.4s *.si4s *.br4s *.tr4s"),
                ("All files", "*.*"),
            ],
        )
        if path:
            self.path_var.set(path)
            self.status_var.set("")

    def run_export(self) -> None:
        path = self.path_var.get().strip()
        if not path:
            messagebox.showwarning("Файл не выбран", "Выберите 4s файл.")
            return

        input_path = Path(path)
        self.run_button.config(state="disabled")
        self.status_var.set("Экспорт...")
        thread = threading.Thread(target=self._run_export_worker, args=(input_path,))
        thread.daemon = True
        thread.start()

    def _run_export_worker(self, input_path: Path) -> None:
        try:
            output_path = export_answers(input_path)
        except Exception as exc:
            self.root.after(0, lambda exc=exc: self._export_failed(exc))
            return
        self.root.after(0, lambda: self._export_finished(output_path))

    def _export_finished(self, output_path: Path) -> None:
        self.run_button.config(state="normal")
        self.status_var.set(f"Готово: {output_path}")
        messagebox.showinfo("Готово", f"Файл создан:\n{output_path}")

    def _export_failed(self, exc: Exception) -> None:
        self.run_button.config(state="normal")
        self.status_var.set("Ошибка")
        messagebox.showerror("Ошибка", str(exc))

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    App().run()


if __name__ == "__main__":
    main()
