from time import monotonic
import tkinter as tk
from tkinter import font, ttk

from training import TrainingSession, generate_text
from window_settings import DEFAULT_SIZE, MIN_SIZE, show_size_dialog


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


# отмечает опечатки после изменения поля ввода
def check_input(event, status_label, session, value_labels):
    input_field = event.widget
    if not input_field.edit_modified():
        return

    input_field.edit_modified(False)
    typed_text = input_field.get("1.0", "end-1c")
    mistakes = session.update(typed_text)

    input_field.tag_remove("mistake", "1.0", "end")
    for position in mistakes:
        start = f"1.0 + {position} chars"
        input_field.tag_add("mistake", start, f"{start} + 1 chars")

    if session.finished_at is not None:
        status_label.configure(text="Время вышло. Результат ниже.", fg=ACCENT_COLOR)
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


# добавляет команды тренировки и настройки в меню окна
def create_menu(window, restart, new_text):
    menu_bar = tk.Menu(window)
    training_menu = tk.Menu(menu_bar, tearoff=False)
    training_menu.add_command(label="Начать заново", command=restart)
    training_menu.add_command(label="Новый набор", command=new_text)
    menu_bar.add_cascade(label="Тренировка", menu=training_menu)

    window_menu = tk.Menu(menu_bar, tearoff=False)
    window_menu.add_command(label="Размер окна…", command=lambda: show_size_dialog(window))
    menu_bar.add_cascade(label="Окно", menu=window_menu)
    window.configure(menu=menu_bar)


# создаёт окно и размещает элементы тренировки
def create_window():
    window = tk.Tk()
    window.title("Клавиатурный тренажёр")
    default_width, default_height = DEFAULT_SIZE
    window.geometry(f"{default_width}x{default_height}")
    window.minsize(*MIN_SIZE)
    window.configure(bg=WINDOW_COLOR)
    session = TrainingSession(generate_text())
    timer_job = None

    content = tk.Frame(window, bg=WINDOW_COLOR)
    content.pack(fill="both", expand=True, padx=30, pady=18)

    fixed_font_family = font.nametofont("TkFixedFont", root=window).actual("family")
    typing_font = (fixed_font_family, -18)
    heading_font = ("Arial", 15, "bold")

    tk.Label(
        content, text="Текст для набора", bg=WINDOW_COLOR, fg=TEXT_COLOR, font=heading_font
    ).pack(anchor="w")
    sample_field = tk.Text(
        content, height=5, wrap="word", padx=14, pady=7,
        bg=PANEL_COLOR, fg=TEXT_COLOR, font=typing_font, relief="flat",
        highlightbackground=BORDER_COLOR, highlightthickness=1, takefocus=False
    )
    sample_field.insert("1.0", session.sample)
    sample_field.configure(state="disabled")
    sample_field.pack(fill="x", pady=(6, 12))

    tk.Label(
        content, text="Ваш ввод", bg=WINDOW_COLOR, fg=TEXT_COLOR, font=heading_font
    ).pack(anchor="w")
    input_field = tk.Text(
        content, height=3, wrap="word", padx=14, pady=7,
        bg=WINDOW_COLOR, fg=TEXT_COLOR, font=typing_font, relief="flat",
        highlightbackground=BORDER_COLOR, highlightcolor=ACCENT_COLOR, highlightthickness=1
    )
    input_field.pack(fill="x", pady=(6, 0))

    status_label = tk.Label(content, text="", anchor="w", height=1, bg=WINDOW_COLOR)
    status_label.pack(fill="x", pady=(3, 5))
    input_field.tag_configure("mistake", foreground=ERROR_COLOR, background=ERROR_BACKGROUND)
    stats_frame, value_labels = create_stats(content)
    stats_frame.pack(fill="x")

    def stop_timer():
        nonlocal timer_job
        if timer_job is not None:
            window.after_cancel(timer_job)
            timer_job = None

    def update_timer():
        nonlocal timer_job
        if session.finish_if_time_is_up(monotonic()):
            timer_job = None
            input_field.configure(state="disabled")
            status_label.configure(text="Время вышло. Результат ниже.", fg=ACCENT_COLOR)
            show_stats(session, value_labels)
            return
        show_stats(session, value_labels)
        timer_job = window.after(250, update_timer)

    def handle_input(event):
        nonlocal timer_job
        check_input(event, status_label, session, value_labels)
        if session.finished_at is not None:
            stop_timer()
        elif session.started_at is not None and timer_job is None:
            timer_job = window.after(250, update_timer)

    # заменяет образец и сбрасывает ввод, подсветку и статистику
    def reset_training(text):
        nonlocal session
        stop_timer()
        session = TrainingSession(text)
        sample_field.configure(state="normal")
        sample_field.replace("1.0", "end-1c", text)
        sample_field.configure(state="disabled")
        sample_field.yview_moveto(0)

        input_field.configure(state="normal")
        input_field.delete("1.0", "end")
        input_field.edit_modified(False)
        input_field.focus_set()
        status_label.configure(text="")
        show_stats(session, value_labels)

    def restart():
        reset_training(session.sample)

    def new_text():
        text = generate_text()
        while text == session.sample:
            text = generate_text()
        reset_training(text)

    def close_window():
        stop_timer()
        window.destroy()

    buttons = tk.Frame(content, bg=WINDOW_COLOR)
    buttons.pack(fill="x", pady=(8, 0))
    ttk.Button(buttons, text="Начать заново", command=restart).pack(side="left")
    ttk.Button(buttons, text="Новый набор", command=new_text).pack(side="left", padx=(8, 0))
    create_menu(window, restart, new_text)

    input_field.bind("<<Modified>>", handle_input)
    input_field.focus_set()
    window.protocol("WM_DELETE_WINDOW", close_window)
    return window


def main():
    window = create_window()
    window.mainloop()


if __name__ == "__main__":
    main()
