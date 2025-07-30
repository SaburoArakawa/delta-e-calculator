import math
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
import numpy as np
from PIL import Image, ImageTk, ImageDraw

class ProfessionalDeltaE2000Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Профессиональный калькулятор Delta E 2000")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Создаем контейнер для прокрутки
        container = ttk.Frame(root)
        container.pack(fill=tk.BOTH, expand=True)
        
        # Добавляем скроллбар
        canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Настройка стилей
        self.style = ttk.Style()
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TButton", padding=6)
        self.style.configure("Title.TLabel", font=("Arial", 14, "bold"), background="#f0f0f0")
        
        self.create_widgets(scrollable_frame)
        self.create_menu()
        
        # Привязка колеса мыши для прокрутки
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1*(event.delta/120)), "units"))
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # Меню файла
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Сбросить", command=self.reset_fields)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)
        
        # Меню справки
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def create_widgets(self, parent):
        main_frame = ttk.Frame(parent, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Профессиональный калькулятор Delta E 2000", 
                              style="Title.TLabel")
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))
        
        # Панель цветовых пространств
        color_space_frame = ttk.LabelFrame(main_frame, text="Цветовое пространство", padding=10)
        color_space_frame.grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky=tk.W+tk.E)
        
        self.color_space_var = tk.StringVar(value="LAB")
        spaces = [("CIELAB", "LAB"), ("sRGB", "RGB"), ("CMYK", "CMYK")]
        
        for i, (text, value) in enumerate(spaces):
            rb = ttk.Radiobutton(
                color_space_frame, 
                text=text, 
                variable=self.color_space_var, 
                value=value,
                command=self.update_input_fields
            )
            rb.grid(row=0, column=i, padx=10, pady=5, sticky=tk.W)
        
        # Поля ввода для цветов
        self.input_frame = ttk.Frame(main_frame)
        self.input_frame.grid(row=2, column=0, columnspan=3, pady=10, sticky=tk.W+tk.E)
        
        # Создадим изначальные поля для LAB
        self.create_lab_input_fields()
        
        # Кнопки выбора цвета
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(btn_frame, text="Выбрать цвет 1", command=lambda: self.choose_color(1)).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Выбрать цвет 2", command=lambda: self.choose_color(2)).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Поменять цвета местами", command=self.swap_colors).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Рассчитать Delta E", command=self.calculate_delta_e,
                  style="Accent.TButton").grid(row=0, column=3, padx=5)
        
        # Результат
        self.result_var = tk.StringVar(value="Delta E 2000: ")
        result_frame = ttk.Frame(main_frame)
        result_frame.grid(row=4, column=0, columnspan=3, pady=15)
        
        result_label = ttk.Label(result_frame, textvariable=self.result_var, 
                               font=("Arial", 14, "bold"))
        result_label.pack()
        
        # Визуализация цветов
        colors_frame = ttk.LabelFrame(main_frame, text="Визуализация цветов", padding=10)
        colors_frame.grid(row=5, column=0, columnspan=3, pady=10, sticky=tk.W+tk.E)
        
        # Canvas для цветов
        self.color_canvas1 = tk.Canvas(colors_frame, width=200, height=150, 
                                      relief=tk.GROOVE, bd=2, bg="white")
        self.color_canvas1.grid(row=0, column=0, padx=15, pady=5)
        
        self.color_info1 = ttk.Label(colors_frame, text="Цвет 1: Не задан", font=("Arial", 9))
        self.color_info1.grid(row=1, column=0)
        
        self.color_canvas2 = tk.Canvas(colors_frame, width=200, height=150, 
                                      relief=tk.GROOVE, bd=2, bg="white")
        self.color_canvas2.grid(row=0, column=1, padx=15, pady=5)
        
        self.color_info2 = ttk.Label(colors_frame, text="Цвет 2: Не задан", font=("Arial", 9))
        self.color_info2.grid(row=1, column=1)
        
        # Gradient
        self.gradient_canvas = tk.Canvas(colors_frame, width=200, height=50, 
                                        relief=tk.GROOVE, bd=1, bg="#f8f8f8")
        self.gradient_canvas.grid(row=0, column=2, rowspan=2, padx=15, pady=5)
        
        # Шкала различимости
        difference_frame = ttk.LabelFrame(main_frame, text="Шкала различимости Delta E", padding=10)
        difference_frame.grid(row=6, column=0, columnspan=3, pady=10, sticky=tk.W+tk.E)
        
        info_text = (
            "• 0.0 - 0.5: Неразличимо человеческим глазом\n"
            "• 0.5 - 1.5: Едва заметно при тщательном сравнении\n"
            "• 1.5 - 3.0: Заметно при сравнении\n"
            "• 3.0 - 6.0: Заметно без сравнения\n"
            "• 6.0 - 12.0: Значительная разница\n"
            "• >12.0: Совершенно разные цвета"
        )
        ttk.Label(difference_frame, text=info_text, justify=tk.LEFT).pack(anchor=tk.W)
        
        # История расчетов
        history_frame = ttk.LabelFrame(main_frame, text="История расчетов", padding=10)
        history_frame.grid(row=7, column=0, columnspan=3, pady=10, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # Добавляем скроллбар для истории
        history_scrollbar = ttk.Scrollbar(history_frame)
        history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_list = tk.Listbox(history_frame, width=80, height=5, yscrollcommand=history_scrollbar.set)
        self.history_list.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        history_scrollbar.config(command=self.history_list.yview)
        
        # Статус бар
        self.status_var = tk.StringVar(value="Готов")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                             relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=8, column=0, columnspan=3, sticky=tk.W+tk.E)
        
        # Настройка веса колонок
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
    
    def validate_input(self, value, min_val, max_val, param_name, color_num):
        """Проверка ввода на допустимый диапазон значений"""
        try:
            num = float(value)
            if not (min_val <= num <= max_val):
                raise ValueError(f"{param_name} должен быть в диапазоне [{min_val}, {max_val}] для цвета {color_num}")
            return num
        except ValueError as e:
            self.status_var.set(f"Ошибка: {str(e)}")
            messagebox.showerror("Ошибка ввода", str(e))
            raise
    
    def create_lab_input_fields(self):
        # Очистка предыдущих полей
        for widget in self.input_frame.winfo_children():
            widget.destroy()
        
        # Цвет 1
        color1_frame = ttk.LabelFrame(self.input_frame, text="Цвет 1", padding=10)
        color1_frame.grid(row=0, column=0, padx=5, pady=5, sticky=tk.N)
        
        self.entries1 = []
        ranges = [
            ("L* (светлота 0-100):", 0, 100),
            ("a* (красно-зелёный -128-127):", -128, 127),
            ("b* (жёлто-синий -128-127):", -128, 127)
        ]
        
        for i, (param, min_val, max_val) in enumerate(ranges):
            ttk.Label(color1_frame, text=param).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(color1_frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, "50.0" if i == 0 else "0.0")
            
            # Добавляем валидацию
            entry.config(validatecommand=(
                entry.register(lambda val: self.validate_numeric(val, min_val, max_val)),
                '%P'
            ))
            
            self.entries1.append(entry)
        
        # Цвет 2
        color2_frame = ttk.LabelFrame(self.input_frame, text="Цвет 2", padding=10)
        color2_frame.grid(row=0, column=1, padx=5, pady=5, sticky=tk.N)
        
        self.entries2 = []
        for i, (param, min_val, max_val) in enumerate(ranges):
            ttk.Label(color2_frame, text=param).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(color2_frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, "55.0" if i == 0 else "10.0")
            
            # Добавляем валидацию
            entry.config(validatecommand=(
                entry.register(lambda val: self.validate_numeric(val, min_val, max_val)),
                '%P'
            ))
            
            self.entries2.append(entry)
        
        # Информационная панель
        info_frame = ttk.LabelFrame(self.input_frame, text="Информация", padding=10)
        info_frame.grid(row=0, column=2, padx=5, pady=5, sticky=tk.N)
        
        info_text = (
            "CIELAB - равноконтрастное цветовое пространство\n\n"
            "L*: Светлота (0=чёрный, 100=белый)\n"
            "a*: Красно-зелёная ось\n"
            "b*: Жёлто-синяя ось\n\n"
            "Используется стандартный наблюдатель 2°\n"
            "и источник света D65"
        )
        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack()
    
    def validate_numeric(self, value, min_val, max_val):
        """Проверка, является ли ввод числом в допустимом диапазоне"""
        if value == "":
            return True
        try:
            num = float(value)
            return min_val <= num <= max_val
        except ValueError:
            return False
    
    def create_rgb_input_fields(self):
        # Очистка предыдущих полей
        for widget in self.input_frame.winfo_children():
            widget.destroy()
        
        # Цвет 1
        color1_frame = ttk.LabelFrame(self.input_frame, text="Цвет 1", padding=10)
        color1_frame.grid(row=0, column=0, padx=5, pady=5, sticky=tk.N)
        
        self.entries1 = []
        ranges = [
            ("R (0-255):", 0, 255),
            ("G (0-255):", 0, 255),
            ("B (0-255):", 0, 255)
        ]
        
        for i, (param, min_val, max_val) in enumerate(ranges):
            ttk.Label(color1_frame, text=param).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(color1_frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, "100" if i == 0 else "150" if i == 1 else "200")
            
            # Добавляем валидацию
            entry.config(validatecommand=(
                entry.register(lambda val: self.validate_numeric(val, min_val, max_val)),
                '%P'
            ))
            
            self.entries1.append(entry)
        
        # Цвет 2
        color2_frame = ttk.LabelFrame(self.input_frame, text="Цвет 2", padding=10)
        color2_frame.grid(row=0, column=1, padx=5, pady=5, sticky=tk.N)
        
        self.entries2 = []
        for i, (param, min_val, max_val) in enumerate(ranges):
            ttk.Label(color2_frame, text=param).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(color2_frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, "120" if i == 0 else "180" if i == 1 else "90")
            
            # Добавляем валидацию
            entry.config(validatecommand=(
                entry.register(lambda val: self.validate_numeric(val, min_val, max_val)),
                '%P'
            ))
            
            self.entries2.append(entry)
        
        # Информационная панель
        info_frame = ttk.LabelFrame(self.input_frame, text="Информация", padding=10)
        info_frame.grid(row=0, column=2, padx=5, pady=5, sticky=tk.N)
        
        info_text = (
            "sRGB - стандартное цветовое пространство\nдля мониторов и интернета\n\n"
            "R: Красный канал\n"
            "G: Зелёный канал\n"
            "B: Синий канал\n\n"
            "Значения в диапазоне 0-255\n"
            "Цвета будут преобразованы в LAB\n"
            "для расчета Delta E 2000"
        )
        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack()
    
    def create_cmyk_input_fields(self):
        # Очистка предыдущих полей
        for widget in self.input_frame.winfo_children():
            widget.destroy()
        
        # Цвет 1
        color1_frame = ttk.LabelFrame(self.input_frame, text="Цвет 1", padding=10)
        color1_frame.grid(row=0, column=0, padx=5, pady=5, sticky=tk.N)
        
        self.entries1 = []
        ranges = [
            ("C (0-100%):", 0, 100),
            ("M (0-100%):", 0, 100),
            ("Y (0-100%):", 0, 100),
            ("K (0-100%):", 0, 100)
        ]
        
        for i, (param, min_val, max_val) in enumerate(ranges):
            ttk.Label(color1_frame, text=param).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(color1_frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, "20" if i == 0 else "40" if i == 1 else "60" if i == 2 else "10")
            
            # Добавляем валидацию
            entry.config(validatecommand=(
                entry.register(lambda val: self.validate_numeric(val, min_val, max_val)),
                '%P'
            ))
            
            self.entries1.append(entry)
        
        # Цвет 2
        color2_frame = ttk.LabelFrame(self.input_frame, text="Цвет 2", padding=10)
        color2_frame.grid(row=0, column=1, padx=5, pady=5, sticky=tk.N)
        
        self.entries2 = []
        for i, (param, min_val, max_val) in enumerate(ranges):
            ttk.Label(color2_frame, text=param).grid(row=i, column=0, sticky=tk.W, pady=2)
            entry = ttk.Entry(color2_frame, width=12, validate="key")
            entry.grid(row=i, column=1, padx=5, pady=2)
            entry.insert(0, "30" if i == 0 else "50" if i == 1 else "70" if i == 2 else "20")
            
            # Добавляем валидацию
            entry.config(validatecommand=(
                entry.register(lambda val: self.validate_numeric(val, min_val, max_val)),
                '%P'
            ))
            
            self.entries2.append(entry)
        
        # Информационная панель
        info_frame = ttk.LabelFrame(self.input_frame, text="Информация", padding=10)
        info_frame.grid(row=0, column=2, padx=5, pady=5, sticky=tk.N)
        
        info_text = (
            "CMYK - субтрактивная цветовая модель\nиспользуемая в полиграфии\n\n"
            "C: Голубой\n"
            "M: Пурпурный\n"
            "Y: Жёлтый\n"
            "K: Чёрный\n\n"
            "Значения в процентах (0-100%)\n"
            "Цвета будут преобразованы в LAB\n"
            "через RGB для расчета Delta E 2000"
        )
        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack()
    
    def update_input_fields(self):
        space = self.color_space_var.get()
        if space == "LAB":
            self.create_lab_input_fields()
        elif space == "RGB":
            self.create_rgb_input_fields()
        elif space == "CMYK":
            self.create_cmyk_input_fields()
    
    def choose_color(self, color_num):
        color = colorchooser.askcolor(title=f"Выберите цвет {color_num}")
        if color[1]:
            r, g, b = [int(x) for x in color[0]]
            space = self.color_space_var.get()
            
            if space == "RGB":
                entries = self.entries1 if color_num == 1 else self.entries2
                entries[0].delete(0, tk.END)
                entries[0].insert(0, str(r))
                entries[1].delete(0, tk.END)
                entries[1].insert(0, str(g))
                entries[2].delete(0, tk.END)
                entries[2].insert(0, str(b))
            elif space == "LAB":
                lab = self.rgb_to_lab((r, g, b))
                entries = self.entries1 if color_num == 1 else self.entries2
                for i in range(3):
                    entries[i].delete(0, tk.END)
                    entries[i].insert(0, f"{lab[i]:.2f}")
            elif space == "CMYK":
                cmyk = self.rgb_to_cmyk((r, g, b))
                entries = self.entries1 if color_num == 1 else self.entries2
                for i in range(4):
                    entries[i].delete(0, tk.END)
                    entries[i].insert(0, f"{cmyk[i]:.1f}")
    
    def swap_colors(self):
        # Сохраняем значения
        vals1 = [e.get() for e in self.entries1]
        vals2 = [e.get() for e in self.entries2]
        
        # Меняем местами
        for i, e in enumerate(self.entries1):
            e.delete(0, tk.END)
            e.insert(0, vals2[i])
        
        for i, e in enumerate(self.entries2):
            e.delete(0, tk.END)
            e.insert(0, vals1[i])
    
    def reset_fields(self):
        self.update_input_fields()
        self.result_var.set("Delta E 2000: ")
        self.color_canvas1.config(bg="white")
        self.color_canvas2.config(bg="white")
        self.color_info1.config(text="Цвет 1: Не задан")
        self.color_info2.config(text="Цвет 2: Не задан")
        self.gradient_canvas.delete("all")
        self.status_var.set("Поля сброшены")
        self.history_list.delete(0, tk.END)
    
    def show_about(self):
        about_text = (
            "Профессиональный калькулятор Delta E 2000\n\n"
            "Версия 2.0\n\n"
            "Функции:\n"
            "- Точный расчёт Delta E 2000 (CIEDE2000)\n"
            "- Поддержка цветовых пространств: LAB, RGB, CMYK\n"
            "- Визуализация цветов и градиента\n"
            "- Конвертация между цветовыми моделями\n"
            "- История расчётов\n"
            "- Выбор цветов из палитры"
        )
        messagebox.showinfo("О программе", about_text)
    
    def calculate_delta_e(self):
        try:
            space = self.color_space_var.get()
            
            if space == "LAB":
                # Проверка диапазонов для LAB
                lab1 = []
                for i, (min_val, max_val, param) in enumerate([
                    (0, 100, "Светлота (L*)"), 
                    (-128, 127, "Координата a*"), 
                    (-128, 127, "Координата b*")
                ]):
                    val = self.validate_input(self.entries1[i].get(), min_val, max_val, param, 1)
                    lab1.append(val)
                
                lab2 = []
                for i, (min_val, max_val, param) in enumerate([
                    (0, 100, "Светлота (L*)"), 
                    (-128, 127, "Координата a*"), 
                    (-128, 127, "Координата b*")
                ]):
                    val = self.validate_input(self.entries2[i].get(), min_val, max_val, param, 2)
                    lab2.append(val)
                
                rgb1 = self.lab_to_rgb(lab1)
                rgb2 = self.lab_to_rgb(lab2)
                
            elif space == "RGB":
                # Проверка диапазонов для RGB
                rgb1 = []
                for i, (min_val, max_val, param) in enumerate([
                    (0, 255, "Красный канал (R)"), 
                    (0, 255, "Зелёный канал (G)"), 
                    (0, 255, "Синий канал (B)")
                ]):
                    val = self.validate_input(self.entries1[i].get(), min_val, max_val, param, 1)
                    rgb1.append(val)
                
                rgb2 = []
                for i, (min_val, max_val, param) in enumerate([
                    (0, 255, "Красный канал (R)"), 
                    (0, 255, "Зелёный канал (G)"), 
                    (0, 255, "Синий канал (B)")
                ]):
                    val = self.validate_input(self.entries2[i].get(), min_val, max_val, param, 2)
                    rgb2.append(val)
                
                lab1 = self.rgb_to_lab(rgb1)
                lab2 = self.rgb_to_lab(rgb2)
                
            elif space == "CMYK":
                # Проверка диапазонов для CMYK
                cmyk1 = []
                for i, (min_val, max_val, param) in enumerate([
                    (0, 100, "Голубой (C)"), 
                    (0, 100, "Пурпурный (M)"), 
                    (0, 100, "Жёлтый (Y)"), 
                    (0, 100, "Чёрный (K)")
                ]):
                    val = self.validate_input(self.entries1[i].get(), min_val, max_val, param, 1)
                    cmyk1.append(val)
                
                cmyk2 = []
                for i, (min_val, max_val, param) in enumerate([
                    (0, 100, "Голубой (C)"), 
                    (0, 100, "Пурпурный (M)"), 
                    (0, 100, "Жёлтый (Y)"), 
                    (0, 100, "Чёрный (K)")
                ]):
                    val = self.validate_input(self.entries2[i].get(), min_val, max_val, param, 2)
                    cmyk2.append(val)
                
                rgb1 = self.cmyk_to_rgb(cmyk1)
                rgb2 = self.cmyk_to_rgb(cmyk2)
                lab1 = self.rgb_to_lab(rgb1)
                lab2 = self.rgb_to_lab(rgb2)
            
            # Дополнительная проверка перед расчетом
            if not all(isinstance(x, (int, float)) for x in lab1 + lab2):
                raise ValueError("Некорректные значения цветов")
            
            delta_e = self.delta_e_2000(lab1, lab2)
            self.result_var.set(f"Delta E 2000: {delta_e:.4f}")
            
            # Визуализация цветов
            hex1 = self.rgb_to_hex(rgb1)
            hex2 = self.rgb_to_hex(rgb2)
            
            self.color_canvas1.config(bg=hex1)
            self.color_canvas2.config(bg=hex2)
            
            self.color_info1.config(text=f"Цвет 1: {hex1} | LAB: {lab1[0]:.1f}, {lab1[1]:.1f}, {lab1[2]:.1f}")
            self.color_info2.config(text=f"Цвет 2: {hex2} | LAB: {lab2[0]:.1f}, {lab2[1]:.1f}, {lab2[2]:.1f}")
            
            # Создание градиента
            self.create_gradient(rgb1, rgb2)
            
            # Добавление в историю
            color_space_name = {"LAB": "LAB", "RGB": "sRGB", "CMYK": "CMYK"}[space]
            history_entry = f"ΔE: {delta_e:.4f} | {color_space_name}: {self.get_values_string()}"
            self.history_list.insert(0, history_entry)
            
            # Ограничение истории
            if self.history_list.size() > 10:
                self.history_list.delete(10, tk.END)
            
            self.status_var.set("Расчёт завершён успешно")
            
        except ValueError as e:
            self.status_var.set(f"Ошибка: {str(e)}")
            messagebox.showerror("Ошибка", str(e))
        except Exception as e:
            self.status_var.set("Критическая ошибка: остановка операции")
            messagebox.showerror("Критическая ошибка", 
                               f"Произошла критическая ошибка:\n{str(e)}\n\n"
                               "Операция остановлена для предотвращения сбоя на производстве.")
    
    def get_values_string(self):
        space = self.color_space_var.get()
        vals1 = "/".join([e.get() for e in self.entries1])
        vals2 = "/".join([e.get() for e in self.entries2])
        return f"({vals1}) → ({vals2})"
    
    def create_gradient(self, rgb1, rgb2):
        width, height = 200, 50
        img = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(img)
        
        for x in range(width):
            ratio = x / (width - 1)
            r = int(rgb1[0] + (rgb2[0] - rgb1[0]) * ratio)
            g = int(rgb1[1] + (rgb2[1] - rgb1[1]) * ratio)
            b = int(rgb1[2] + (rgb2[2] - rgb1[2]) * ratio)
            draw.line([(x, 0), (x, height)], fill=(r, g, b))
        
        self.gradient_img = ImageTk.PhotoImage(img)
        self.gradient_canvas.create_image(0, 0, anchor=tk.NW, image=self.gradient_img)
        self.gradient_canvas.image = self.gradient_img
    
    def rgb_to_hex(self, rgb):
        r, g, b = [max(0, min(255, int(x))) for x in rgb]
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def rgb_to_lab(self, rgb):
        # Конвертация sRGB в CIELAB через XYZ
        r, g, b = [x / 255.0 for x in rgb]
        
        # Дегаммирование sRGB
        r = r / 12.92 if r <= 0.04045 else ((r + 0.055) / 1.055) ** 2.4
        g = g / 12.92 if g <= 0.04045 else ((g + 0.055) / 1.055) ** 2.4
        b = b / 12.92 if b <= 0.04045 else ((b + 0.055) / 1.055) ** 2.4
        
        # Преобразование в XYZ (D65)
        x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
        y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
        z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041
        
        # Нормализация по D65
        x /= 0.95047
        z /= 1.08883
        
        # Преобразование в LAB
        x = self.xyz_to_lab(x)
        y = self.xyz_to_lab(y)
        z = self.xyz_to_lab(z)
        
        l_val = max(0, 116 * y - 16)
        a_val = 500 * (x - y)
        b_val = 200 * (y - z)
        
        return [l_val, a_val, b_val]
    
    def xyz_to_lab(self, value):
        return value ** (1/3) if value > 0.008856 else 7.787 * value + 16/116
    
    def lab_to_rgb(self, lab):
        # Конвертация CIELAB в sRGB через XYZ
        l_val, a_val, b_val = lab
        
        # Преобразование в XYZ
        y = (l_val + 16) / 116
        x = a_val / 500 + y
        z = y - b_val / 200
        
        x = self.lab_to_xyz(x)
        y = self.lab_to_xyz(y)
        z = self.lab_to_xyz(z)
        
        # Денормализация (D65)
        x *= 0.95047
        z *= 1.08883
        
        # Преобразование XYZ в линейный RGB
        r = x * 3.2404542 + y * -1.5371385 + z * -0.4985314
        g = x * -0.9692660 + y * 1.8760108 + z * 0.0415560
        b = x * 0.0556434 + y * -0.2040259 + z * 1.0572252
        
        # Гамма-коррекция для sRGB
        r = 12.92 * r if r <= 0.0031308 else 1.055 * (r ** (1/2.4)) - 0.055
        g = 12.92 * g if g <= 0.0031308 else 1.055 * (g ** (1/2.4)) - 0.055
        b = 12.92 * b if b <= 0.0031308 else 1.055 * (b ** (1/2.4)) - 0.055
        
        # Преобразование в 0-255
        r = int(max(0, min(255, r * 255)))
        g = int(max(0, min(255, g * 255)))
        b = int(max(0, min(255, b * 255)))
        
        return [r, g, b]
    
    def lab_to_xyz(self, value):
        cube = value ** 3
        return cube if cube > 0.008856 else (value - 16/116) / 7.787
    
    def cmyk_to_rgb(self, cmyk):
        c, m, y, k = [x / 100.0 for x in cmyk]
        r = 255 * (1 - c) * (1 - k)
        g = 255 * (1 - m) * (1 - k)
        b = 255 * (1 - y) * (1 - k)
        return [r, g, b]
    
    def rgb_to_cmyk(self, rgb):
        r, g, b = [x / 255.0 for x in rgb]
        k = 1 - max(r, g, b)
        if k == 1:
            return [0, 0, 0, 100]
        c = (1 - r - k) / (1 - k)
        m = (1 - g - k) / (1 - k)
        y = (1 - b - k) / (1 - k)
        return [c*100, m*100, y*100, k*100]
    
    def delta_e_2000(self, lab1, lab2):
        # Реализация алгоритма CIEDE2000
        L1, a1, b1 = lab1
        L2, a2, b2 = lab2
        
        # Константы
        kL, kC, kH = 1.0, 1.0, 1.0
        
        # Шаг 1: Расчёт хроматичности
        C1 = math.sqrt(a1**2 + b1**2)
        C2 = math.sqrt(a2**2 + b2**2)
        C_avg = (C1 + C2) / 2
        
        # Шаг 2: Поправочный коэффициент a
        G = 0.5 * (1 - math.sqrt(C_avg**7 / (C_avg**7 + 25**7)))
        a1p = a1 * (1 + G)
        a2p = a2 * (1 + G)
        
        # Шаг 3: Обновление хроматичности
        C1p = math.sqrt(a1p**2 + b1**2)
        C2p = math.sqrt(a2p**2 + b2**2)
        C_avgp = (C1p + C2p) / 2
        
        # Шаг 4: Расчёт углов тона
        h1p = math.degrees(math.atan2(b1, a1p)) % 360
        h2p = math.degrees(math.atan2(b2, a2p)) % 360
        
        # Шаг 5: Разница углов
        if abs(h1p - h2p) <= 180:
            dh = h2p - h1p
        else:
            dh = (h2p - h1p) + 360 if h2p <= h1p else h2p - h1p - 360
        
        # Шаг 6: Средний угол
        if C1p * C2p == 0:
            h_avg = h1p + h2p
        else:
            if abs(h1p - h2p) > 180:
                h_avg = (h1p + h2p + 360) / 2
            else:
                h_avg = (h1p + h2p) / 2
        h_avg %= 360
        
        # Шаг 7: Весовые коэффициенты
        T = 1 - 0.17 * math.cos(math.radians(h_avg - 30)) + \
            0.24 * math.cos(math.radians(2 * h_avg)) + \
            0.32 * math.cos(math.radians(3 * h_avg + 6)) - \
            0.20 * math.cos(math.radians(4 * h_avg - 63))
        
        dL = L2 - L1
        dCp = C2p - C1p
        dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh) / 2)
        
        L_avg = (L1 + L2) / 2
        S_L = 1 + (0.015 * (L_avg - 50)**2) / math.sqrt(20 + (L_avg - 50)**2)
        S_C = 1 + 0.045 * C_avgp
        S_H = 1 + 0.015 * C_avgp * T
        
        # Шаг 8: Коррекция вращения
        dTheta = 30 * math.exp(-((h_avg - 275) / 25)**2)
        R_C = 2 * math.sqrt(C_avgp**7 / (C_avgp**7 + 25**7))
        R_T = -math.sin(math.radians(2 * dTheta)) * R_C
        
        # Финальный расчёт
        term1 = dL / (kL * S_L)
        term2 = dCp / (kC * S_C)
        term3 = dHp / (kH * S_H)
        
        return math.sqrt(term1**2 + term2**2 + term3**2 + R_T * term2 * term3)

if __name__ == "__main__":
    root = tk.Tk()
    app = ProfessionalDeltaE2000Calculator(root)
    root.mainloop()
