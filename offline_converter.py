"""Offline converter GUI tool.

This module provides a small Tkinter app that lets a user choose a file and run
an offline "conversion" task in a background thread. The default conversion is
simulated via sleep and returns a status string.
"""

from __future__ import annotations

import os
import queue
import threading
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover
    import tkinter as tk


def convert_file(file_path: str, delay_seconds: float = 5.0) -> str:
    """Convert a file path into a status message.

    The conversion is intentionally simulated to preserve existing behavior.

    Args:
        file_path: Absolute or relative path to the input file.
        delay_seconds: Optional simulated processing delay.

    Returns:
        A status message beginning with "Converted:" or "Error:".
    """
    if not file_path:
        return "Error: No file selected"

    if not os.path.exists(file_path):
        return "Error: File doesn't exist"

    try:
        if delay_seconds > 0:
            time.sleep(delay_seconds)
        return f"Converted: {os.path.basename(file_path)}"
    except Exception as exc:  # pragma: no cover - defensive fallback
        return f"Error: {exc}"


@dataclass
class ConversionResult:
    """Result payload posted from worker threads to UI thread."""

    message: str


class OfflineConverterApp:
    """Tkinter UI wrapper for offline file conversion."""

    def __init__(self, root: Any):
        import tkinter as tk
        from tkinter import filedialog, ttk

        self.tk = tk
        self.ttk = ttk
        self.filedialog = filedialog

        self.root = root
        self.root.title("Offline Converter Tool")
        self.root.geometry("460x260")

        self.selected_file_path: str = ""
        self.selected_file_var = self.tk.StringVar(value="Select file to convert")
        self.status_var = self.tk.StringVar(value="")

        self.result_queue: queue.Queue[ConversionResult] = queue.Queue(maxsize=2)
        self.worker_running = False

        self._build_ui()
        self._poll_queue()

    def _build_ui(self) -> None:
        self.tk.Label(self.root, text="Select File", font=("Arial", 12)).pack(pady=(15, 5))

        file_frame = self.ttk.Frame(self.root)
        file_frame.pack(fill="x", padx=12, pady=5)

        select_button = self.ttk.Button(file_frame, text="Browse Files", command=self.open_file)
        select_button.pack(side="left", padx=(0, 8))

        result_label = self.tk.Label(
            file_frame,
            textvariable=self.selected_file_var,
            font=("Arial", 10),
            fg="blue",
            anchor="w",
        )
        result_label.pack(fill="x", expand=True)

        convert_frame = self.ttk.Frame(self.root)
        convert_frame.pack(pady=(10, 20))

        self.convert_button = self.ttk.Button(
            convert_frame,
            text="Convert",
            state="disabled",
            command=self.start_conversion,
        )
        self.convert_button.pack(side="left", padx=6)

        self.run_again_button = self.ttk.Button(
            convert_frame,
            text="Run Again",
            state="disabled",
            command=self.start_conversion,
        )
        self.run_again_button.pack(side="left", padx=6)

        status_label = self.tk.Label(self.root, textvariable=self.status_var, font=("Arial", 10), fg="green")
        status_label.pack(pady=(20, 5))

    def open_file(self) -> None:
        path = self.filedialog.askopenfilename(title="Open File", filetypes=[("All files", "*.*")])
        if not path:
            return

        self.selected_file_path = path
        self.selected_file_var.set(f"Selected: {os.path.basename(path)}")
        self.status_var.set("")

        self.convert_button.config(state="normal")
        self.run_again_button.config(state="disabled")

    def start_conversion(self) -> None:
        if self.worker_running:
            return

        if not self.selected_file_path:
            self.status_var.set("Error: No file selected")
            return

        self.worker_running = True
        self.convert_button.config(state="disabled")
        self.run_again_button.config(state="disabled")
        self.status_var.set("Converting...")

        threading.Thread(target=self._conversion_worker, args=(self.selected_file_path,), daemon=True).start()

    def _conversion_worker(self, file_path: str) -> None:
        message = convert_file(file_path)
        try:
            self.result_queue.put_nowait(ConversionResult(message=message))
        except queue.Full:
            # Drop oldest result and keep the newest so UI reflects latest action.
            try:
                _ = self.result_queue.get_nowait()
            except queue.Empty:
                pass
            self.result_queue.put_nowait(ConversionResult(message=message))

    def _poll_queue(self) -> None:
        try:
            result = self.result_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self._poll_queue)
            return

        self._update_status(result.message)
        self.worker_running = False
        if self.selected_file_path:
            self.convert_button.config(state="normal")
            self.run_again_button.config(state="normal")

        self.root.after(100, self._poll_queue)

    def _update_status(self, message: str) -> None:
        self.status_var.set(message)


def main() -> None:
    import tkinter as tk

    root = tk.Tk()
    OfflineConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
