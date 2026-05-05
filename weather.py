import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
from datetime import datetime
import subprocess

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.records = []

        self.create_widgets()
    
    def create_widgets(self):
        # Ввод данных
        input_frame = tk.Frame(self.root)
        input_frame.pack(padx=10, pady=10, fill='x')

        # Дата
        tk.Label(input_frame, text="Дата (DD-MM-YYYY):").grid(row=0, column=0, sticky='e')
        self.date_entry = tk.Entry(input_frame)
        self.date_entry.grid(row=0, column=1)

        # Температура
        tk.Label(input_frame, text="Температура (+/-):").grid(row=1, column=0, sticky='e')
        self.temp_entry = tk.Entry(input_frame)
        self.temp_entry.grid(row=1, column=1)

        # Описание погоды
        tk.Label(input_frame, text="Описание:").grid(row=2, column=0, sticky='e')
        self.desc_entry = tk.Entry(input_frame)
        self.desc_entry.grid(row=2, column=1)

        # Осадки
        tk.Label(input_frame, text="Осадки:").grid(row=3, column=0, sticky='e')
        self.precip_var = tk.BooleanVar()
        tk.Radiobutton(input_frame, text="Да", variable=self.precip_var, value=True).grid(row=3, column=1, sticky='w')
        tk.Radiobutton(input_frame, text="Нет", variable=self.precip_var, value=False).grid(row=3, column=1, sticky='e')

        # Кнопка добавления
        add_btn = tk.Button(self.root, text="Добавить запись", command=self.add_record)
        add_btn.pack(pady=5)

        # Таблица
        self.tree = ttk.Treeview(self.root, columns=("Дата", "Температура", "Описание", "Осадки"), show='headings')
        for col in ("Дата", "Температура", "Описание", "Осадки"):
            self.tree.heading(col, text=col)
        self.tree.pack(padx=10, pady=10, fill='both', expand=True)

        # Фильтры
        filter_frame = tk.Frame(self.root)
        filter_frame.pack(padx=10, pady=5, fill='x')

        # По дате
        tk.Label(filter_frame, text="Фильтр по дате (DD-MM-YYYY):").grid(row=0, column=0)
        self.filter_date_entry = tk.Entry(filter_frame)
        self.filter_date_entry.grid(row=0, column=1)
        tk.Button(filter_frame, text="Показать за дату", command=self.filter_by_date).grid(row=0, column=2)

        # По температуре
        tk.Label(filter_frame, text="Температура выше (°C):").grid(row=1, column=0)
        self.filter_temp_entry = tk.Entry(filter_frame)
        self.filter_temp_entry.grid(row=1, column=1)
        tk.Button(filter_frame, text="Показать выше", command=self.filter_by_temp).grid(row=1, column=2)

        # Сброс фильтров
        tk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters).grid(row=2, column=1, pady=5)

        # Меню для сохранения/загрузки
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Сохранить в JSON", command=self.save_json)
        file_menu.add_command(label="Загрузить из JSON", command=self.load_json)

        # Меню для Git
        git_menu = tk.Menu(menubar, tearoff=0)
        git_menu.add_command(label="Инициализация Git", command=self.git_init)
        git_menu.add_command(label="Добавить файлы", command=self.git_add)
        git_menu.add_command(label="Коммит", command=self.git_commit)
        git_menu.add_command(label="Пуш", command=self.git_push)

        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Git", menu=git_menu)

        self.root.config(menu=menubar)

    def add_record(self):
        date_str = self.date_entry.get()
        temp_str = self.temp_entry.get()
        desc = self.desc_entry.get()
        precip = self.precip_var.get()

        # Проверка формата даты
        if not self.validate_date(date_str):
            messagebox.showerror("Ошибка", "Некорректный формат даты.")
            return

        # Проверка, что температура число
        try:
            temperature = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом.")
            return

        # Проверка описания
        if not desc.strip():
            messagebox.showerror("Ошибка", "Описание не должно быть пустым.")
            return

        record = {
            "date": date_str,
            "temperature": temperature,
            "description": desc,
            "precipitation": precip
        }
        self.records.append(record)
        self.refresh_table()
        self.clear_inputs()

    def refresh_table(self, data=None):
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Заполнение таблицы
        data_to_show = data if data is not None else self.records
        for rec in data_to_show:
            precip_str = "Да" if rec["precipitation"] else "Нет"
            self.tree.insert('', 'end', values=(rec["date"], rec["temperature"], rec["description"], precip_str))

    def clear_inputs(self):
        self.date_entry.delete(0, tk.END)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precip_var.set(False)

    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%d-%m-%Y")
            return True
        except ValueError:
            return False

    def filter_by_date(self):
        date_filter = self.filter_date_entry.get()
        if not self.validate_date(date_filter):
            messagebox.showerror("Ошибка", "Некорректный формат даты.")
            return
        filtered = [rec for rec in self.records if rec["date"] == date_filter]
        self.refresh_table(filtered)

    def filter_by_temp(self):
        temp_str = self.filter_temp_entry.get()
        try:
            temp_threshold = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Значение температуры должно быть числом.")
            return
        filtered = [rec for rec in self.records if rec["temperature"] > temp_threshold]
        self.refresh_table(filtered)

    def reset_filters(self):
        self.refresh_table()

    def save_json(self):
        filename = filedialog.asksaveasfilename(defaultextension=".json",
                                                filetypes=[("JSON файлы", "*.json")])
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Готово", "Данные сохранены!")

    def load_json(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON файлы", "*.json")])
        if filename:
            with open(filename, 'r', encoding='utf-8') as f:
                self.records = json.load(f)
            self.refresh_table()
            messagebox.showinfo("Готово", "Данные загружены!")

    # --- Методы для Git ---
    def git_init(self):
        try:
            subprocess.run(["git", "init"], check=True)
            messagebox.showinfo("Git", "Инициализация репозитория выполнена.")
        except subprocess.CalledProcessError:
            messagebox.showerror("Git", "Ошибка при инициализации Git.")

    def git_add(self):
        try:
            subprocess.run(["git", "add", "."], check=True)
            messagebox.showinfo("Git", "Файлы добавлены в индекс.")
        except subprocess.CalledProcessError:
            messagebox.showerror("Git", "Ошибка при добавлении файлов.")

    def git_commit(self):
        msg = "Автоматический коммит"
        try:
            subprocess.run(["git", "commit", "-m", msg], check=True)
            messagebox.showinfo("Git", "Коммит выполнен успешно.")
        except subprocess.CalledProcessError:
            messagebox.showerror("Git", "Ошибка при выполнении коммита.")

    def git_push(self):
        try:
            subprocess.run(["git", "push"], check=True)
            messagebox.showinfo("Git", "Отправка выполнена.")
        except subprocess.CalledProcessError:
            messagebox.showerror("Git", "Ошибка при отправке в удаленный репозиторий.")
        except FileNotFoundError:
            messagebox.showerror("Git", "Git не найден. Убедитесь, что Git установлен и добавлен в PATH.")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()
