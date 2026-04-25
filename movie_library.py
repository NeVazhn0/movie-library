import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# Имя файла для хранения данных
DATA_FILE = "movies.json"

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("800x600")
        
        # Хранилище фильмов
        self.movies = []
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка данных из JSON
        self.load_data()
        
        # Обновление таблицы
        self.refresh_table()
        
    def create_widgets(self):
        # === Панель ввода ===
        input_frame = ttk.LabelFrame(self.root, text="Добавление фильма", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Поля ввода
        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w", padx=5)
        self.title_entry = ttk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(input_frame, text="Жанр:").grid(row=0, column=2, sticky="w", padx=5)
        self.genre_entry = ttk.Entry(input_frame, width=20)
        self.genre_entry.grid(row=0, column=3, padx=5, pady=2)
        
        ttk.Label(input_frame, text="Год выпуска:").grid(row=1, column=0, sticky="w", padx=5)
        self.year_entry = ttk.Entry(input_frame, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")
        
        ttk.Label(input_frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="w", padx=5)
        self.rating_entry = ttk.Entry(input_frame, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=2, sticky="w")
        
        # Кнопка добавления
        self.add_btn = ttk.Button(input_frame, text="Добавить фильм", command=self.add_movie)
        self.add_btn.grid(row=1, column=4, padx=20, pady=2)
        
        # === Панель фильтрации ===
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(filter_frame, text="Фильтр по жанру:").pack(side="left", padx=5)
        self.filter_genre_entry = ttk.Entry(filter_frame, width=20)
        self.filter_genre_entry.pack(side="left", padx=5)
        
        ttk.Label(filter_frame, text="Год выпуска:").pack(side="left", padx=5)
        self.filter_year_entry = ttk.Entry(filter_frame, width=10)
        self.filter_year_entry.pack(side="left", padx=5)
        
        self.filter_btn = ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter)
        self.filter_btn.pack(side="left", padx=5)
        
        self.reset_filter_btn = ttk.Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter)
        self.reset_filter_btn.pack(side="left", padx=5)
        
        # === Таблица фильмов ===
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создание таблицы с прокруткой
        self.tree = ttk.Treeview(table_frame, columns=("title", "genre", "year", "rating"), show="headings")
        
        self.tree.heading("title", text="Название")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("year", text="Год")
        self.tree.heading("rating", text="Рейтинг")
        
        self.tree.column("title", width=250)
        self.tree.column("genre", width=150)
        self.tree.column("year", width=80)
        self.tree.column("rating", width=80)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Кнопка удаления
        self.delete_btn = ttk.Button(self.root, text="Удалить выбранный фильм", command=self.delete_movie)
        self.delete_btn.pack(pady=5)
        
    def add_movie(self):
        """Добавление фильма с проверкой ввода"""
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()
        
        # Проверка заполнения
        if not title or not genre or not year or not rating:
            messagebox.showerror("Ошибка", "Заполните все поля!")
            return
        
        # Проверка года
        try:
            year_int = int(year)
            current_year = datetime.now().year
            if year_int < 1888 or year_int > current_year:  # 1888 - первый фильм
                messagebox.showerror("Ошибка", f"Год должен быть от 1888 до {current_year}!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть целым числом!")
            return
        
        # Проверка рейтинга
        try:
            rating_float = float(rating)
            if rating_float < 0 or rating_float > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            return
        
        # Добавление фильма
        movie = {
            "title": title,
            "genre": genre,
            "year": year_int,
            "rating": rating_float
        }
        self.movies.append(movie)
        self.save_data()
        self.refresh_table()
        
        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", f"Фильм '{title}' добавлен!")
        
    def delete_movie(self):
        """Удаление выбранного фильма"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите фильм для удаления!")
            return
        
        # Получение названия фильма из выбранной строки
        item = self.tree.item(selected[0])
        title = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить фильм '{title}'?"):
            # Удаление из списка по названию
            self.movies = [m for m in self.movies if m['title'] != title]
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", f"Фильм '{title}' удален!")
    
    def apply_filter(self):
        """Применение фильтрации"""
        filter_genre = self.filter_genre_entry.get().strip().lower()
        filter_year = self.filter_year_entry.get().strip()
        
        filtered = self.movies.copy()
        
        if filter_genre:
            filtered = [m for m in filtered if filter_genre in m['genre'].lower()]
        
        if filter_year:
            try:
                year_int = int(filter_year)
                filtered = [m for m in filtered if m['year'] == year_int]
            except ValueError:
                messagebox.showerror("Ошибка", "Год для фильтрации должен быть числом!")
                return
        
        self.refresh_table(filtered)
    
    def reset_filter(self):
        """Сброс фильтрации"""
        self.filter_genre_entry.delete(0, tk.END)
        self.filter_year_entry.delete(0, tk.END)
        self.refresh_table()
    
    def refresh_table(self, movies_list=None):
        """Обновление таблицы"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Если список не передан, используем все фильмы
        if movies_list is None:
            movies_list = self.movies
        
        # Заполнение таблицы
        for movie in movies_list:
            self.tree.insert("", tk.END, values=(
                movie['title'],
                movie['genre'],
                movie['year'],
                f"{movie['rating']:.1f}"
            ))
    
    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")
    
    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    self.movies = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
                self.movies = []

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()