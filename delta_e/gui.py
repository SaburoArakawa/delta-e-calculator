"""Графический интерфейс калькулятора Delta E 2000 на Tkinter."""

from __future__ import annotations

import csv
import tkinter as tk
from collections.abc import Sequence
from tkinter import colorchooser, filedialog, messagebox, ttk

from .conversions import (
    cmyk_to_rgb,
    lab_to_rgb,
    rgb_to_cmyk,
    rgb_to_hex,
    rgb_to_lab,
)
from .core import delta_e_2000

#: Незавершённые числовые вводы, которые пользователь ещё может дописать
#: ("-", ".", "-." и т.п.). Их нельзя приводить к float, но блокировать нельзя.
_PARTIAL_NUMBERS = frozenset({"", "-", "+", ".", "-.", "+."})


def describe_delta_e(value: float) -> str:
    """Текстовая интерпретация значения ΔE00 по шкале различимости."""
    if value <= 0.5:
        return "неразличимо человеческим глазом"
    if value <= 1.5:
        return "едва заметно при тщательном сравнении"
    if value <= 3.0:
        return "заметно при сравнении"
    if value <= 6.0:
        return "заметно без сравнения"
    if value <= 12.0:
        return "значительная разница"
    return "совершенно разные цвета"


class ProfessionalDeltaE2000Calculator:
    """Главное окно калькулятора CIEDE2000."""

    #: Подписи и диапазоны полей для каждого цветового пространства.
    ENTRY_RANGES: dict[str, list[tuple[str, float, float]]] = {
        "LAB": [
            ("L* (светлота 0-100):", 0.0, 100.0),
            ("a* (красно-зелёный -128-127):", -128.0, 127.0),
            ("b* (жёлто-синий -128-127):", -128.0, 127.0),
        ],
        "RGB": [
            ("R (0-255):", 0.0, 255.0),
            ("G (0-255):", 0.0, 255.0),
            ("B (0-255):", 0.0, 255.0),
        ],
        "CMYK": [
            ("C (0-100%):", 0.0, 100.0),
            ("M (0-100%):", 0.0, 100.0),
            ("Y (0-100%):", 0.0, 100.0),
            ("K (0-100%):", 0.0, 100.0),
        ],
    }

    DEFAULTS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
        "LAB": (("50.0", "0.0", "0.0"), ("55.0", "10.0", "10.0")),
        "RGB": (("100", "150", "200"), ("120", "180", "90")),
        "CMYK": (("20", "40", "60", "10"), ("30", "50", "70", "20")),
    }

    INFO_TEXT: dict[str, str] = {
        "LAB": (
            "CIELAB - равноконтрастное цветовое пространство\n\n"
            "L*: Светлота (0=чёрный, 100=белый)\n"
            "a*: Красно-зелёная ось\n"
            "b*: Жёлто-синяя ось\n\n"
            "Используется стандартный наблюдатель 2°\n"
            "и источник света D65"
        ),
        "RGB": (
            "sRGB - стандартное цветовое пространство\nдля мониторов и интернета\n\n"
            "R: Красный канал\nG: Зелёный канал\nB: Синий канал\n\n"
            "Значения в диапазоне 0-255\n"
            "Цвета будут преобразованы в LAB\nдля расчёта Delta E 2000"
        ),
        "CMYK": (
            "CMYK - субтрактивная цветовая модель,\nиспользуемая в полиграфии\n\n"
            "C: Голубой\nM: Пурпурный\nY: Жёлтый\nK: Чёрный\n\n"
            "Значения в процентах (0-100%)\n"
            "Конверсия без ICC-профиля - это лишь\nэкранный предпросмотр"
        ),
    }

    #: Диапазоны для проверки при расчёте.
    CHECK_RANGES: dict[str, list[tuple[float, float, str]]] = {
        "LAB": [
            (0.0, 100.0, "Светлота (L*)"),
            (-128.0, 127.0, "Координата a*"),
            (-128.0, 127.0, "Координата b*"),
        ],
        "RGB": [
            (0.0, 255.0, "Красный канал (R)"),
            (0.0, 255.0, "Зелёный канал (G)"),
            (0.0, 255.0, "Синий канал (B)"),
        ],
        "CMYK": [
            (0.0, 100.0, "Голубой (C)"),
            (0.0, 100.0, "Пурпурный (M)"),
            (0.0, 100.0, "Жёлтый (Y)"),
            (0.0, 100.0, "Чёрный (K)"),
        ],
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Профессиональный калькулятор Delta E 2000")
        self.root.geometry("860x760")
        self.root.minsize(760, 600)
        self.root.resizable(True, True)

        # Контейнер с прокруткой.
        container = ttk.Frame(root)
        container.pack(fill=tk.BOTH, expand=True)

        self._scroll_canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self._scroll_canvas.yview)
        scrollable_frame = ttk.Frame(self._scroll_canvas)

        self._scroll_window = self._scroll_canvas.create_window(
            (0, 0), window=scrollable_frame, anchor="nw"
        )
        scrollable_frame.bind(
            "<Configure>",
            lambda _e: self._scroll_canvas.configure(scrollregion=self._scroll_canvas.bbox("all")),
        )
        self._scroll_canvas.bind(
            "<Configure>",
            lambda e: self._scroll_canvas.itemconfigure(self._scroll_window, width=e.width),
        )
        self._scroll_canvas.configure(yscrollcommand=scrollbar.set)

        self._scroll_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Колесо мыши работает только над областью прокрутки.
        self._scroll_canvas.bind("<Enter>", self._bind_wheel)
        self._scroll_canvas.bind("<Leave>", self._unbind_wheel)

        self.style = ttk.Style()
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TButton", padding=6)
        self.style.configure("Title.TLabel", font=("Arial", 14, "bold"), background="#f0f0f0")

        self.create_widgets(scrollable_frame)
        self.create_menu()

        self.root.bind("<Return>", lambda _e: self.calculate_delta_e())

    # ------------------------------------------------------------------ меню

    def create_menu(self) -> None:
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Сбросить", command=self.reset_fields, accelerator="Ctrl+R")
        file_menu.add_command(label="Экспорт истории…", command=self.export_history)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menubar)
        self.root.bind("<Control-r>", lambda _e: self.reset_fields())

    # ---------------------------------------------------------------- виджеты

    def create_widgets(self, parent: ttk.Frame) -> None:
        main_frame = ttk.Frame(parent, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="Профессиональный калькулятор Delta E 2000",
            style="Title.TLabel",
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))

        color_space_frame = ttk.LabelFrame(main_frame, text="Цветовое пространство", padding=10)
        color_space_frame.grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky=tk.W + tk.E)

        self.color_space_var = tk.StringVar(value="LAB")
        spaces = [("CIELAB", "LAB"), ("sRGB", "RGB"), ("CMYK", "CMYK")]
        for i, (text, value) in enumerate(spaces):
            ttk.Radiobutton(
                color_space_frame,
                text=text,
                variable=self.color_space_var,
                value=value,
                command=self.update_input_fields,
            ).grid(row=0, column=i, padx=10, pady=5, sticky=tk.W)

        self.input_frame = ttk.Frame(main_frame)
        self.input_frame.grid(row=2, column=0, columnspan=3, pady=10, sticky=tk.W + tk.E)
        self.update_input_fields()

        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=10)

        ttk.Button(btn_frame, text="Выбрать цвет 1", command=lambda: self.choose_color(1)).grid(
            row=0, column=0, padx=5
        )
        ttk.Button(btn_frame, text="Выбрать цвет 2", command=lambda: self.choose_color(2)).grid(
            row=0, column=1, padx=5
        )
        ttk.Button(btn_frame, text="Поменять цвета местами", command=self.swap_colors).grid(
            row=0, column=2, padx=5
        )
        ttk.Button(btn_frame, text="Рассчитать Delta E", command=self.calculate_delta_e).grid(
            row=0, column=3, padx=5
        )

        result_frame = ttk.Frame(main_frame)
        result_frame.grid(row=4, column=0, columnspan=3, pady=15)

        self.result_var = tk.StringVar(value="Delta E 2000: ")
        ttk.Label(
            result_frame, textvariable=self.result_var, font=("Arial", 14, "bold")
        ).pack()

        self.interpretation_var = tk.StringVar(value="")
        ttk.Label(result_frame, textvariable=self.interpretation_var, font=("Arial", 10)).pack()

        colors_frame = ttk.LabelFrame(main_frame, text="Визуализация цветов", padding=10)
        colors_frame.grid(row=5, column=0, columnspan=3, pady=10, sticky=tk.W + tk.E)

        self.color_canvas1 = tk.Canvas(
            colors_frame, width=200, height=150, relief=tk.GROOVE, bd=2, bg="white"
        )
        self.color_canvas1.grid(row=0, column=0, padx=15, pady=5)

        self.color_info1 = ttk.Label(colors_frame, text="Цвет 1: Не задан", font=("Arial", 9))
        self.color_info1.grid(row=1, column=0)

        self.color_canvas2 = tk.Canvas(
            colors_frame, width=200, height=150, relief=tk.GROOVE, bd=2, bg="white"
        )
        self.color_canvas2.grid(row=0, column=1, padx=15, pady=5)

        self.color_info2 = ttk.Label(colors_frame, text="Цвет 2: Не задан", font=("Arial", 9))
        self.color_info2.grid(row=1, column=1)

        self.gradient_canvas = tk.Canvas(
            colors_frame, width=200, height=50, relief=tk.GROOVE, bd=1, bg="#f8f8f8"
        )
        self.gradient_canvas.grid(row=0, column=2, rowspan=2, padx=15, pady=5)

        difference_frame = ttk.LabelFrame(main_frame, text="Шкала различимости Delta E", padding=10)
        difference_frame.grid(row=6, column=0, columnspan=3, pady=10, sticky=tk.W + tk.E)

        info_text = (
            "• 0.0 - 0.5: Неразличимо человеческим глазом\n"
            "• 0.5 - 1.5: Едва заметно при тщательном сравнении\n"
            "• 1.5 - 3.0: Заметно при сравнении\n"
            "• 3.0 - 6.0: Заметно без сравнения\n"
            "• 6.0 - 12.0: Значительная разница\n"
            "• >12.0: Совершенно разные цвета"
        )
        ttk.Label(difference_frame, text=info_text, justify=tk.LEFT).pack(anchor=tk.W)

        history_frame = ttk.LabelFrame(main_frame, text="История расчётов", padding=10)
        history_frame.grid(row=7, column=0, columnspan=3, pady=10, sticky=tk.W + tk.E + tk.N + tk.S)

        history_scrollbar = ttk.Scrollbar(history_frame)
        history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_list = tk.Listbox(
            history_frame, width=80, height=5, yscrollcommand=history_scrollbar.set
        )
        self.history_list.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        history_scrollbar.config(command=self.history_list.yview)

        self.status_var = tk.StringVar(value="Готов")
        status_bar = ttk.Label(
            main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W
        )
        status_bar.grid(row=8, column=0, columnspan=3, sticky=tk.W + tk.E)

        for column in range(3):
            main_frame.columnconfigure(column, weight=1)

    # ------------------------------------------------------------- ввод данных

    @staticmethod
    def _is_number_prefix(text: str) -> bool:
        """Может ли ``text`` быть началом (или целым) числом."""
        if text in _PARTIAL_NUMBERS:
            return True
        try:
            float(text)
        except ValueError:
            return False
        return True

    def _validate_entry(self, text: str, low: float, high: float) -> bool:
        """Проверка ввода по мере набора: допускает незавершённые числа."""
        if not self._is_number_prefix(text):
            return False
        if text in _PARTIAL_NUMBERS:
            return True
        return low <= float(text) <= high

    def _create_color_entries(
        self, parent: ttk.Frame, column: int, title: str, defaults: Sequence[str]
    ) -> list[ttk.Entry]:
        ranges = self.ENTRY_RANGES[self.color_space_var.get()]
        frame = ttk.LabelFrame(parent, text=title, padding=10)
        frame.grid(row=0, column=column, padx=5, pady=5, sticky=tk.N)

        entries: list[ttk.Entry] = []
        for i, (label, low, high) in enumerate(ranges):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, defaults[i])
            # low/high привязаны как значения по умолчанию, иначе все поля
            # проверялись бы по диапазону последнего поля (замыкание цикла).
            entry.config(
                validatecommand=(
                    entry.register(
                        lambda text, lo=low, hi=high: self._validate_entry(text, lo, hi)
                    ),
                    "%P",
                )
            )
            entries.append(entry)
        return entries

    def update_input_fields(self) -> None:
        """Перестроить поля ввода под выбранное цветовое пространство."""
        for widget in self.input_frame.winfo_children():
            widget.destroy()

        space = self.color_space_var.get()
        defaults1, defaults2 = self.DEFAULTS[space]
        self.entries1 = self._create_color_entries(self.input_frame, 0, "Цвет 1", defaults1)
        self.entries2 = self._create_color_entries(self.input_frame, 1, "Цвет 2", defaults2)

        info_frame = ttk.LabelFrame(self.input_frame, text="Информация", padding=10)
        info_frame.grid(row=0, column=2, padx=5, pady=5, sticky=tk.N)
        ttk.Label(info_frame, text=self.INFO_TEXT[space], justify=tk.LEFT).pack()

    # Обратная совместимость с исходным кодом.
    create_lab_input_fields = update_input_fields
    create_rgb_input_fields = update_input_fields
    create_cmyk_input_fields = update_input_fields

    def validate_input(
        self, value: str, min_val: float, max_val: float, param_name: str, color_num: int
    ) -> float:
        """Проверка введённого значения при расчёте."""
        try:
            num = float(value)
        except ValueError as error:
            message = f"{param_name}: введите число для цвета {color_num}"
            self.status_var.set(f"Ошибка: {message}")
            messagebox.showerror("Ошибка ввода", message)
            raise ValueError(message) from error
        if not min_val <= num <= max_val:
            message = (
                f"{param_name} должен быть в диапазоне "
                f"[{min_val:g}, {max_val:g}] для цвета {color_num}"
            )
            self.status_var.set(f"Ошибка: {message}")
            messagebox.showerror("Ошибка ввода", message)
            raise ValueError(message)
        return num

    # ------------------------------------------------------------ действия

    def choose_color(self, color_num: int) -> None:
        color = colorchooser.askcolor(title=f"Выберите цвет {color_num}")
        if not color[1]:
            return
        r, g, b = (int(x) for x in color[0])
        space = self.color_space_var.get()
        entries = self.entries1 if color_num == 1 else self.entries2

        if space == "RGB":
            values = [str(r), str(g), str(b)]
        elif space == "LAB":
            values = [f"{x:.2f}" for x in rgb_to_lab((r, g, b))]
        else:
            values = [f"{x:.1f}" for x in rgb_to_cmyk((r, g, b))]

        for entry, value in zip(entries, values, strict=True):
            entry.delete(0, tk.END)
            entry.insert(0, value)

    def swap_colors(self) -> None:
        vals1 = [e.get() for e in self.entries1]
        vals2 = [e.get() for e in self.entries2]
        for entry, value in zip(self.entries1, vals2, strict=True):
            entry.delete(0, tk.END)
            entry.insert(0, value)
        for entry, value in zip(self.entries2, vals1, strict=True):
            entry.delete(0, tk.END)
            entry.insert(0, value)

    def reset_fields(self) -> None:
        self.update_input_fields()
        self.result_var.set("Delta E 2000: ")
        self.interpretation_var.set("")
        self.color_canvas1.config(bg="white")
        self.color_canvas2.config(bg="white")
        self.color_info1.config(text="Цвет 1: Не задан")
        self.color_info2.config(text="Цвет 2: Не задан")
        self.gradient_canvas.delete("all")
        self.status_var.set("Поля сброшены")

    def export_history(self) -> None:
        if self.history_list.size() == 0:
            messagebox.showinfo("Экспорт истории", "История расчётов пуста.")
            return
        path = filedialog.asksaveasfilename(
            title="Сохранить историю расчётов",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("Все файлы", "*.*")],
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle, delimiter=";")
            writer.writerow(["#", "Запись"])
            for index in range(self.history_list.size()):
                writer.writerow([index + 1, self.history_list.get(index)])
        self.status_var.set(f"История сохранена: {path}")

    def show_about(self) -> None:
        about_text = (
            "Профессиональный калькулятор Delta E 2000\n\n"
            "Версия 2.1\n\n"
            "Функции:\n"
            "- Точный расчёт Delta E 2000 (CIEDE2000)\n"
            "- Цветовые пространства: LAB, sRGB, CMYK\n"
            "- Визуализация цветов и градиента\n"
            "- Конвертация между цветовыми моделями\n"
            "- История расчётов с экспортом в CSV\n"
            "- Выбор цветов из палитры\n\n"
            "Формула: Sharma, Wu, Dalal (2005)."
        )
        messagebox.showinfo("О программе", about_text)

    # -------------------------------------------------------------- расчёт

    def _read_values(
        self, entries: Sequence[ttk.Entry], color_num: int
    ) -> list[float]:
        space = self.color_space_var.get()
        return [
            self.validate_input(entry.get(), low, high, name, color_num)
            for entry, (low, high, name) in zip(entries, self.CHECK_RANGES[space], strict=True)
        ]

    def _collect_colors(
        self,
    ) -> tuple[Sequence[float], Sequence[float], Sequence[float], Sequence[float]]:
        """Прочитать поля и вернуть (lab1, lab2, rgb1, rgb2)."""
        space = self.color_space_var.get()
        values1 = self._read_values(self.entries1, 1)
        values2 = self._read_values(self.entries2, 2)

        if space == "LAB":
            return values1, values2, lab_to_rgb(values1), lab_to_rgb(values2)
        if space == "RGB":
            return rgb_to_lab(values1), rgb_to_lab(values2), values1, values2
        rgb1 = cmyk_to_rgb(values1)
        rgb2 = cmyk_to_rgb(values2)
        return rgb_to_lab(rgb1), rgb_to_lab(rgb2), rgb1, rgb2

    def calculate_delta_e(self) -> None:
        try:
            lab1, lab2, rgb1, rgb2 = self._collect_colors()
            value = delta_e_2000(lab1, lab2)
            self.result_var.set(f"Delta E 2000: {value:.4f}")
            self.interpretation_var.set(describe_delta_e(value))

            hex1 = rgb_to_hex(rgb1)
            hex2 = rgb_to_hex(rgb2)
            self.color_canvas1.config(bg=hex1)
            self.color_canvas2.config(bg=hex2)
            self.color_info1.config(
                text=f"Цвет 1: {hex1} | LAB: {lab1[0]:.1f}, {lab1[1]:.1f}, {lab1[2]:.1f}"
            )
            self.color_info2.config(
                text=f"Цвет 2: {hex2} | LAB: {lab2[0]:.1f}, {lab2[1]:.1f}, {lab2[2]:.1f}"
            )

            self.create_gradient(rgb1, rgb2)

            space = self.color_space_var.get()
            color_space_name = {"LAB": "LAB", "RGB": "sRGB", "CMYK": "CMYK"}[space]
            history_entry = f"ΔE: {value:.4f} | {color_space_name}: {self.get_values_string()}"
            self.history_list.insert(0, history_entry)
            if self.history_list.size() > 10:
                self.history_list.delete(10, tk.END)

            self.status_var.set("Расчёт завершён успешно")

        except ValueError as error:
            self.status_var.set(f"Ошибка: {error}")
        except Exception as error:  # noqa: BLE001 -- защита от падения GUI
            self.status_var.set("Критическая ошибка: остановка операции")
            messagebox.showerror(
                "Критическая ошибка",
                f"Произошла критическая ошибка:\n{error}\n\n"
                "Операция остановлена для предотвращения сбоя на производстве.",
            )

    def get_values_string(self) -> str:
        vals1 = "/".join(e.get() for e in self.entries1)
        vals2 = "/".join(e.get() for e in self.entries2)
        return f"({vals1}) → ({vals2})"

    # -------------------------------------------------------- визуализация

    def create_gradient(self, rgb1: Sequence[float], rgb2: Sequence[float]) -> None:
        """Нарисовать градиент между цветами средствами Tkinter (без Pillow)."""
        canvas = self.gradient_canvas
        canvas.delete("all")
        width = int(canvas["width"])
        height = int(canvas["height"])
        for x in range(width):
            ratio = x / (width - 1)
            r = round(rgb1[0] + (rgb2[0] - rgb1[0]) * ratio)
            g = round(rgb1[1] + (rgb2[1] - rgb1[1]) * ratio)
            b = round(rgb1[2] + (rgb2[2] - rgb1[2]) * ratio)
            color = (
                f"#{max(0, min(255, r)):02x}"
                f"{max(0, min(255, g)):02x}"
                f"{max(0, min(255, b)):02x}"
            )
            canvas.create_line(x, 0, x, height, fill=color)

    # ------------------------------------------------------------ прокрутка

    def _bind_wheel(self, _event: tk.Event | None = None) -> None:
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self._scroll_canvas.bind_all(sequence, self._on_mousewheel)

    def _unbind_wheel(self, _event: tk.Event | None = None) -> None:
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self._scroll_canvas.unbind_all(sequence)

    def _on_mousewheel(self, event: tk.Event) -> None:
        num = getattr(event, "num", None)
        if num == 4:
            delta = -1
        elif num == 5:
            delta = 1
        else:
            delta = int(-event.delta / 120)
        self._scroll_canvas.yview_scroll(delta, "units")


def main() -> None:
    """Открыть окно калькулятора."""
    root = tk.Tk()
    ProfessionalDeltaE2000Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
