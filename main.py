
import tkinter as tk
from tkinter import ttk
import json
import os

FILE = "tasks.json"

# Цветовая палитра
BG = "#F5F5F7"
WHITE = "#FFFFFF"
TEXT = "#292936"
MUTED = "#9999A8"
ACCENT = "#8175C9"
GREEN = "#8BAE98"
BORDER = "#E9E8EF"


class TodoApp:

    def __init__(self, root):
        self.root = root
        self.root.title("My Tasks")
        self.root.geometry("620x700")
        self.root.minsize(480, 550)
        self.root.configure(bg=BG)

        self.tasks = self.load_tasks()
        self.filter_mode = "all"

        self.setup_style()
        self.create_interface()
        self.render_tasks()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Task.TCheckbutton",
            background=WHITE,
            foreground=TEXT,
            font=("Segoe UI", 11)
        )

    def load_tasks(self):
        if os.path.exists(FILE):
            try:
                with open(FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def save_tasks(self):
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=4)

    def create_interface(self):

        # Заголовок
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=35, pady=(35, 10))

        tk.Label(
            header,
            text="MY TASKS",
            font=("Segoe UI", 10, "bold"),
            fg=ACCENT,
            bg=BG
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Мои задачи",
            font=("Segoe UI", 27, "bold"),
            fg=TEXT,
            bg=BG
        ).pack(anchor="w", pady=(5, 0))

        tk.Label(
            header,
            text="Маленькие шаги — большие результаты.",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=BG
        ).pack(anchor="w", pady=(3, 10))

        # Статистика
        self.stats = tk.Label(
            header,
            text="",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=BG
        )
        self.stats.pack(anchor="w", pady=8)

        # Поле добавления задачи
        add_frame = tk.Frame(
            self.root,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        add_frame.pack(fill="x", padx=35, pady=15)

        self.entry = tk.Entry(
            add_frame,
            font=("Segoe UI", 12),
            bd=0,
            bg=WHITE,
            fg=TEXT,
            insertbackground=ACCENT
        )
        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=15,
            pady=17
        )

        self.entry.insert(0, "Добавить новую задачу...")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<Return>", lambda e: self.add_task())

        tk.Button(
            add_frame,
            text="+",
            font=("Segoe UI", 19),
            bg=ACCENT,
            fg=WHITE,
            bd=0,
            width=3,
            cursor="hand2",
            command=self.add_task
        ).pack(side="right", padx=5, pady=5)

        # Фильтры
        filters = tk.Frame(self.root, bg=BG)
        filters.pack(fill="x", padx=35, pady=10)

        self.filter_buttons = {}

        for name, value in [
            ("Все", "all"),
            ("Активные", "active"),
            ("Выполненные", "done")
        ]:
            btn = tk.Button(
                filters,
                text=name,
                font=("Segoe UI", 9),
                bd=0,
                padx=12,
                pady=7,
                cursor="hand2",
                command=lambda v=value: self.change_filter(v)
            )
            btn.pack(side="left", padx=(0, 7))
            self.filter_buttons[value] = btn

        # Область задач
        container = tk.Frame(self.root, bg=BG)
        container.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=10
        )

        self.canvas = tk.Canvas(
            container,
            bg=BG,
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.task_frame = tk.Frame(
            self.canvas,
            bg=BG
        )

        self.task_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.task_frame,
            anchor="nw"
        )

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(
                self.window_id,
                width=e.width
            )
        )

        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Нижняя панель
        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=35, pady=15)

        tk.Button(
            footer,
            text="Удалить выполненные",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=BG,
            bd=0,
            cursor="hand2",
            command=self.clear_completed
        ).pack(side="right")

        self.change_filter("all")

    def clear_placeholder(self, event):
        if self.entry.get() == "Добавить новую задачу...":
            self.entry.delete(0, tk.END)

    def add_task(self):
        title = self.entry.get().strip()

        if not title or title == "Добавить новую задачу...":
            return

        self.tasks.append({
            "title": title,
            "done": False
        })

        self.entry.delete(0, tk.END)
        self.save_tasks()
        self.render_tasks()

    def toggle_task(self, index):
        self.tasks[index]["done"] = not self.tasks[index]["done"]
        self.save_tasks()
        self.render_tasks()

    def delete_task(self, index):
        self.tasks.pop(index)
        self.save_tasks()
        self.render_tasks()

    def clear_completed(self):
        self.tasks = [
            task for task in self.tasks
            if not task["done"]
        ]
        self.save_tasks()
        self.render_tasks()

    def change_filter(self, mode):
        self.filter_mode = mode

        for key, button in self.filter_buttons.items():
            if key == mode:
                button.configure(
                    bg=ACCENT,
                    fg=WHITE
                )
            else:
                button.configure(
                    bg=WHITE,
                    fg=MUTED
                )

        self.render_tasks()

    def render_tasks(self):

        for widget in self.task_frame.winfo_children():
            widget.destroy()

        total = len(self.tasks)
        completed = sum(t["done"] for t in self.tasks)
        remaining = total - completed

        self.stats.configure(
            text=f"Всего: {total}     Выполнено: {completed}     Осталось: {remaining}"
        )

        visible = [
            (i, task)
            for i, task in enumerate(self.tasks)
            if (
                self.filter_mode == "all"
                or (self.filter_mode == "active" and not task["done"])
                or (self.filter_mode == "done" and task["done"])
            )
        ]

        if not visible:
            message = (
                "Пока здесь ничего нет ✦"
                if not self.tasks
                else "Здесь пока нет задач."
            )

            tk.Label(
                self.task_frame,
                text=message,
                font=("Segoe UI", 12),
                fg=MUTED,
                bg=BG,
                pady=40
            ).pack(fill="x")

        for index, task in visible:

            card = tk.Frame(
                self.task_frame,
                bg=WHITE,
                highlightbackground=BORDER,
                highlightthickness=1
            )
            card.pack(fill="x", pady=5)

            var = tk.BooleanVar(value=task["done"])

            checkbox = tk.Checkbutton(
                card,
                variable=var,
                command=lambda i=index: self.toggle_task(i),
                bg=WHITE,
                activebackground=WHITE,
                selectcolor=WHITE,
                fg=ACCENT,
                cursor="hand2"
            )
            checkbox.pack(side="left", padx=(12, 5), pady=12)

            label = tk.Label(
                card,
                text=task["title"],
                font=(
                    "Segoe UI",
                    11,
                    "overstrike" if task["done"] else "normal"
                ),
                fg=MUTED if task["done"] else TEXT,
                bg=WHITE,
                anchor="w",
                justify="left",
                wraplength=380
            )
            label.pack(
                side="left",
                fill="x",
                expand=True,
                pady=15
            )

            tk.Button(
                card,
                text="×",
                font=("Segoe UI", 15),
                fg=MUTED,
                bg=WHITE,
                bd=0,
                cursor="hand2",
                command=lambda i=index: self.delete_task(i)
            ).pack(side="right", padx=12)

        self.canvas.yview_moveto(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
