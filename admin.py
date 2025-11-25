import sqlite3
import datetime

class WorkoutAdmin:
    def __init__(self, db_name='workouts.db'):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Инициализация пустой базы данных"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Удаляем таблицу если существует (для чистого старта)
        cursor.execute('DROP TABLE IF EXISTS workouts')
        
        # Создаем новую пустую таблицу
        cursor.execute('''
            CREATE TABLE workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                exercise_type TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                calories_burned INTEGER,
                notes TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ База данных инициализирована (пустая)")
    
    def add_workout(self):
        """Интерактивное добавление тренировки"""
        print("\n" + "="*40)
        print("ДОБАВЛЕНИЕ НОВОЙ ТРЕНИРОВКИ")
        print("="*40)
        
        # Ввод данных от администратора
        exercise_type = input("Тип тренировки (бег, плавание, йога и т.д.): ").strip()
        if not exercise_type:
            print("❌ Тип тренировки обязателен!")
            return
        
        try:
            duration_minutes = int(input("Длительность (минуты): ").strip())
        except ValueError:
            print("❌ Некорректная длительность!")
            return
        
        calories_input = input("Сожжено калорий (можно пропустить): ").strip()
        calories_burned = int(calories_input) if calories_input else None
        
        notes = input("Заметки (можно пропустить): ").strip() or None
        
        # Добавление в базу данных
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO workouts (date, exercise_type, duration_minutes, calories_burned, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (current_date, exercise_type, duration_minutes, calories_burned, notes))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Тренировка '{exercise_type}' добавлена успешно!")
    
    def add_multiple_workouts(self):
        """Добавление нескольких тренировок за раз"""
        print("\n" + "="*40)
        print("ДОБАВЛЕНИЕ НЕСКОЛЬКИХ ТРЕНИРОВОК")
        print("="*40)
        
        while True:
            self.add_workout()
            continue_add = input("\nДобавить еще тренировку? (y/n): ").strip().lower()
            if continue_add != 'y':
                break
    
    def view_all_workouts(self):
        """Просмотр всех тренировок"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM workouts ORDER BY date DESC')
        workouts = cursor.fetchall()
        
        print("\n" + "="*60)
        print("ВСЕ ТРЕНИРОВКИ В БАЗЕ ДАННЫХ")
        print("="*60)
        
        if not workouts:
            print("📭 База данных пуста")
            return
        
        for workout in workouts:
            print(f"ID: {workout[0]}")
            print(f"📅 Дата: {workout[1]}")
            print(f"🏃 Тип: {workout[2]}")
            print(f"⏱️  Длительность: {workout[3]} мин")
            print(f"🔥 Калории: {workout[4] or 'Не указано'}")
            print(f"📝 Заметки: {workout[5] or 'Нет заметок'}")
            print("-" * 50)
        
        conn.close()
    
    def get_database_stats(self):
        """Получение статистики базы данных"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM workouts')
        total_workouts = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT exercise_type) FROM workouts')
        unique_types = cursor.fetchone()[0]
        
        print(f"\n📊 СТАТИСТИКА БАЗЫ ДАННЫХ:")
        print(f"Всего тренировок: {total_workouts}")
        print(f"Уникальных типов тренировок: {unique_types}")
        
        if total_workouts > 0:
            cursor.execute('SELECT SUM(duration_minutes) FROM workouts')
            total_minutes = cursor.fetchone()[0]
            cursor.execute('SELECT SUM(calories_burned) FROM workouts')
            total_calories = cursor.fetchone()[0] or 0
            
            print(f"Общее время тренировок: {total_minutes} минут")
            print(f"Всего сожжено калорий: {total_calories}")
        
        conn.close()

def run_admin_experiment():
    """Вычислительный эксперимент для администратора с нуля"""
    admin = WorkoutAdmin()
    
    print("=== ВЫЧИСЛИТЕЛЬНЫЙ ЭКСПЕРИМЕНТ: АДМИНИСТРАТОР ===")
    print("Начинаем с ПУСТОЙ базы данных...")
    
    # Шаг 1: Показываем пустую базу
    print("\n1. Проверяем начальное состояние базы данных...")
    admin.view_all_workouts()
    
    # Шаг 2: Добавляем тренировки вручную через интерактивный режим
    print("\n2. Добавляем тренировки в базу данных...")
    
    # Первая тренировка
    print("\n--- Добавление первой тренировки ---")
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO workouts (date, exercise_type, duration_minutes, calories_burned, notes)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Бег",
        30,
        300,
        "Утренняя пробежка в парке"
    ))
    conn.commit()
    conn.close()
    print("✅ Первая тренировка добавлена!")
    
    # Вторая тренировка
    print("\n--- Добавление второй тренировки ---")
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO workouts (date, exercise_type, duration_minutes, calories_burned, notes)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Плавание",
        45,
        400,
        "Бассейн, 20 дорожек кролем"
    ))
    conn.commit()
    conn.close()
    print("✅ Вторая тренировка добавлена!")
    
    # Третья тренировка
    print("\n--- Добавление третьей тренировки ---")
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO workouts (date, exercise_type, duration_minutes, calories_burned, notes)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Йога",
        60,
        200,
        "Вечерняя практика, растяжка"
    ))
    conn.commit()
    conn.close()
    print("✅ Третья тренировка добавлена!")
    
    # Шаг 3: Показываем заполненную базу
    print("\n3. Проверяем состояние базы данных после добавления...")
    admin.view_all_workouts()
    
    # Шаг 4: Статистика
    print("\n4. Анализируем статистику...")
    admin.get_database_stats()
    
    # Шаг 5: Дополнительный анализ
    print("\n5. Дополнительный анализ данных...")
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    
    # Анализ по типам тренировок
    cursor.execute('''
        SELECT exercise_type, 
               COUNT(*) as count,
               AVG(duration_minutes) as avg_duration,
               AVG(calories_burned) as avg_calories
        FROM workouts 
        GROUP BY exercise_type
    ''')
    
    stats = cursor.fetchall()
    
    print("\n📈 АНАЛИЗ ПО ТИПАМ ТРЕНИРОВОК:")
    for stat in stats:
        print(f"  {stat[0]}:")
        print(f"    Количество: {stat[1]}")
        print(f"    Средняя длительность: {stat[2]:.1f} мин")
        print(f"    Средние калории: {stat[3]:.1f}")
    
    # Общая эффективность
    cursor.execute('SELECT SUM(calories_burned) / SUM(duration_minutes) FROM workouts')
    efficiency = cursor.fetchone()[0]
    print(f"\n⚡ Эффективность: {efficiency:.1f} калорий/минуту")
    
    conn.close()

def interactive_admin_mode():
    """Интерактивный режим для администратора"""
    admin = WorkoutAdmin()
    
    while True:
        print("\n" + "="*50)
        print("РЕЖИМ АДМИНИСТРАТОРА - УПРАВЛЕНИЕ БАЗОЙ ДАННЫХ")
        print("="*50)
        print("1 - Добавить одну тренировку")
        print("2 - Добавить несколько тренировок")
        print("3 - Просмотреть все тренировки")
        print("4 - Статистика базы данных")
        print("5 - Запустить вычислительный эксперимент")
        print("0 - Выход")
        
        choice = input("\nВыберите действие: ").strip()
        
        if choice == '1':
            admin.add_workout()
        
        elif choice == '2':
            admin.add_multiple_workouts()
        
        elif choice == '3':
            admin.view_all_workouts()
        
        elif choice == '4':
            admin.get_database_stats()
        
        elif choice == '5':
            run_admin_experiment()
        
        elif choice == '0':
            print("Выход из режима администратора")
            break
        
        else:
            print("❌ Неверный выбор")

if __name__ == "__main__":
    print("🚀 ЗАПУСК ПРОГРАММЫ АДМИНИСТРАТОРА")
    print("Начальное состояние: ПУСТАЯ база данных")
    
    # Запуск эксперимента
    run_admin_experiment()
    
    # Интерактивный режим
    print("\n" + "="*50)
    interactive_admin_mode()