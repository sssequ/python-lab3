import tkinter as tk
from tkinter import ttk


DEFAULT_SIZE = (760, 540)
MIN_SIZE = (640, 480)


# проверяет введённые размеры до изменения окна
def read_window_size(width_text, height_text, max_size):
    try:
        width = int(width_text)
        height = int(height_text)
    except ValueError:
        raise ValueError("Введите ширину и высоту целыми числами.") from None

    min_width, min_height = MIN_SIZE
    if width < min_width or height < min_height:
        raise ValueError(f"Минимальный размер — {min_width} × {min_height} px.")

    max_width, max_height = max_size
    if width > max_width or height > max_height:
        raise ValueError(f"Максимальный размер — {max_width} × {max_height} px.")

    return width, height


# открывает диалог, в котором можно указать ширину и высоту
def show_size_dialog(window):
    dialog = tk.Toplevel(window)
    dialog.title("Размер окна")
    dialog.transient(window)
    dialog.resizable(False, False)

    content = ttk.Frame(dialog, padding=18)
    content.pack(fill="both", expand=True)

    width_text = tk.StringVar(master=dialog, value=str(window.winfo_width()))
    height_text = tk.StringVar(master=dialog, value=str(window.winfo_height()))

    ttk.Label(content, text="Ширина, px").grid(row=0, column=0, sticky="w")
    ttk.Label(content, text="Высота, px").grid(row=0, column=1, sticky="w", padx=(12, 0))

    width_entry = ttk.Entry(content, textvariable=width_text, width=17)
    width_entry.grid(row=1, column=0, sticky="ew", pady=(5, 0))
    ttk.Entry(content, textvariable=height_text, width=17).grid(
        row=1, column=1, sticky="ew", padx=(12, 0), pady=(5, 0)
    )

    min_width, min_height = MIN_SIZE
    ttk.Label(content, text=f"Минимальный размер — {min_width} × {min_height} px.").grid(
        row=2, column=0, columnspan=2, sticky="w", pady=(10, 0)
    )
    error_label = ttk.Label(content, foreground="#a12935", wraplength=320)
    error_label.grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

    def apply_size(event=None):
        try:
            width, height = read_window_size(width_text.get(), height_text.get(), window.maxsize())
            window.geometry(f"{width}x{height}")
        except ValueError as error:
            error_label.configure(text=str(error))
        except tk.TclError:
            error_label.configure(text="Не удалось изменить размер окна.")
        else:
            dialog.destroy()

    buttons = ttk.Frame(content)
    buttons.grid(row=4, column=0, columnspan=2, sticky="e", pady=(12, 0))
    ttk.Button(buttons, text="Отмена", command=dialog.destroy).pack(side="left", padx=(0, 8))
    ttk.Button(buttons, text="Применить", command=apply_size).pack(side="left")

    dialog.bind("<Return>", apply_size)
    dialog.bind("<Escape>", lambda event: dialog.destroy())
    dialog.wait_visibility()
    dialog.grab_set()
    width_entry.focus_set()
    width_entry.selection_range(0, "end")
