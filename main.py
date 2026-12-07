import tkinter as tk
from tkinter import font

from training import TrainingSession


SAMPLE_TEXT = "Сегодня хороший день для тренировки."
WINDOW_COLOR = "#ffffff"
PANEL_COLOR = "#f5f7fb"
TEXT_COLOR = "#18243c"
MUTED_COLOR = "#52627d"
BORDER_COLOR = "#cfd9e6"
ACCENT_COLOR = "#2952ad"
ERROR_COLOR = "#a12935"
ERROR_BACKGROUND = "#fce6e9"


# создаёт подписи для времени, скорости, точности и ошибок
def create_stats(parent):
    stats_frame = tk.Frame(parent, bg=WINDOW_COLOR)
    value_labels = []
    stats = (
        ("Время", "00:00"),
        ("Скорость", "0 симв./мин"),
        ("Точность", "—"),
        ("Ошибки", "0"),
    )

    for column, (title, value) in enumerate(stats):
        stats_frame.columnconfigure(column, weight=1)
        card = tk.Frame(
            stats_frame, bg=PANEL_COLOR,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        card.grid(row=0, column=column, sticky="ew", padx=4)

        tk.Label(
            card, text=title, bg=PANEL_COLOR, fg=MUTED_COLOR
        ).pack(anchor="w", padx=12, pady=(8, 0))
        value_label = tk.Label(
            card, text=value, bg=PANEL_COLOR, fg=TEXT_COLOR, font=("Arial", 17, "bold")
        )
        value_label.pack(anchor="w", padx=12, pady=(2, 9))
        value_labels.append(value_label)

    return stats_frame, value_labels


# показывает текущее или итоговое состояние тренировки
def show_stats(session, value_labels):
    elapsed, speed, accuracy, errors = session.get_stats()
    minutes, seconds = divmod(int(elapsed), 60)
    accuracy_text = "—" if accuracy is None else f"{accuracy}%"
    values = (f"{minutes:02d}:{seconds:02d}", f"{speed} симв./мин", accuracy_text, str(errors))
    for label, value in zip(value_labels, values):
        label.configure(text=value)


# обновляет время и скорость, пока пользователь набирает текст
def update_timer(window, session, value_labels):
    if session.finished_at is None:
        show_stats(session, value_labels)
        window.after(250, update_timer, window, session, value_labels)


# отмечает опечатки после изменения поля ввода
def check_input(event, status_label, session, value_labels):
    input_field = event.widget
    if not input_field.edit_modified():
        return

    input_field.edit_modified(False)
    typed_text = input_field.get("1.0", "end-1c")
    first_input = session.started_at is None and bool(typed_text)
    mistakes = session.update(typed_text)

    input_field.tag_remove("mistake", "1.0", "end")
    for position in mistakes:
        start = f"1.0 + {position} chars"
        input_field.tag_add("mistake", start, f"{start} + 1 chars")

    if session.finished_at is not None:
        status_label.configure(text="Тренировка завершена.", fg=ACCENT_COLOR)
        input_field.configure(state="disabled")
    elif mistakes:
        first_mistake = mistakes[0]
        if first_mistake >= len(session.sample):
            message = "Уберите лишние символы."
        elif session.sample[first_mistake] == " ":
            message = "Ожидался пробел."
        else:
            message = f"Ожидался символ «{session.sample[first_mistake]}»."
        status_label.configure(text=message, fg=ERROR_COLOR)
    else:
        status_label.configure(text="")

    show_stats(session, value_labels)
    if first_input and session.finished_at is None:
        window = input_field.winfo_toplevel()
        window.after(250, update_timer, window, session, value_labels)


# создаёт окно и размещает элементы тренировки
def create_window():
    window = tk.Tk()
    window.title("Клавиатурный тренажёр")
    window.geometry("760x540")
    window.minsize(640, 480)
    window.configure(bg=WINDOW_COLOR)
    session = TrainingSession(SAMPLE_TEXT)

    content = tk.Frame(window, bg=WINDOW_COLOR)
    content.pack(fill="both", expand=True, padx=30, pady=28)

    fixed_font_family = font.nametofont("TkFixedFont", root=window).actual("family")
    typing_font = (fixed_font_family, 19)
    heading_font = ("Arial", 15, "bold")

    tk.Label(
        content, text="Текст для набора", bg=WINDOW_COLOR, fg=TEXT_COLOR, font=heading_font
    ).pack(anchor="w")
    sample_field = tk.Text(
        content, height=2, wrap="word", padx=14, pady=10,
        bg=PANEL_COLOR, fg=TEXT_COLOR, font=typing_font, relief="flat",
        highlightbackground=BORDER_COLOR, highlightthickness=1, takefocus=False
    )
    sample_field.insert("1.0", session.sample)
    sample_field.configure(state="disabled")
    sample_field.pack(fill="x", pady=(8, 24))

    tk.Label(
        content, text="Ваш ввод", bg=WINDOW_COLOR, fg=TEXT_COLOR, font=heading_font
    ).pack(anchor="w")
    input_field = tk.Text(
        content, height=2, wrap="word", padx=14, pady=10,
        bg=WINDOW_COLOR, fg=TEXT_COLOR, font=typing_font, relief="flat",
        highlightbackground=BORDER_COLOR, highlightcolor=ACCENT_COLOR, highlightthickness=1
    )
    input_field.pack(fill="x", pady=(8, 0))

    status_label = tk.Label(content, text="", anchor="w", height=1, bg=WINDOW_COLOR)
    status_label.pack(fill="x", pady=(4, 10))
    input_field.tag_configure("mistake", foreground=ERROR_COLOR, background=ERROR_BACKGROUND)
    stats_frame, value_labels = create_stats(content)
    stats_frame.pack(fill="x")
    input_field.bind(
        "<<Modified>>", lambda event: check_input(event, status_label, session, value_labels)
    )
    input_field.focus_set()
    return window


def main():
    window = create_window()
    window.mainloop()


if __name__ == "__main__":
    main()
