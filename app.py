import sqlite3
from datetime import datetime

class WorkoutViewer:
    def __init__(self, db_name='workouts.db'):
        self.db_name = db_name
        self.check_database()
    
    def check_database(self):
        """Проверка существования базы данных"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM workouts')
            count = cursor.fetchone()[0]
            conn.close()
            
            if count == 0:
                print("⚠️  База данных существует, но пуста")
            else:
                print(f"✅ База данных найдена, записей: {count}")
                
        except sqlite3.OperationalError:
            print("❌ База данных не найдена или повреждена")
    
    def view_workouts_with_pagination(self, page=1, per_page=5):
        """Просмотр тренировок с постраничным выводом"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Общее количество
        cursor.execute('SELECT COUNT(*) FROM workouts')
        total_count = cursor.fetchone()[0]
        
        if total_count == 0:
            print("📭 В базе данных нет тренировок")
            conn.close()
            return
        
        # Расчет страниц
        total_pages = (total_count + per_page - 1) // per_page
        offset = (page - 1) * per_page
        
        cursor.execute('''
            SELECT * FROM workouts 
            ORDER BY date DESC 
            LIMIT ? OFFSET ?
        ''', (per_page, offset))
        
        workouts = cursor.fetchall()
        
        print(f"\n📄 СТРАНИЦА {page} ИЗ {total_pages}")
        print("="*60)
        
        for workout in workouts:
            # Форматируем дату для лучшего отображения
            workout_date = datetime.strptime(workout[1], "%Y-%m-%d %H:%M:%S")
            formatted_date = workout_date.strftime("%d.%m.%Y %H:%M")
            
            print(f"ID: {workout[0]}")
            print(f"📅 {formatted_date}")
            print(f"🏃 {workout[2]}")
            print(f"⏱️  {workout[3]} минут")
            print(f"🔥 {workout[4] or 'Не указано'} калорий")
            print(f"📝 {workout[5] or 'Без заметок'}")
            print("-" * 50)
        
        conn.close()
        return total_pages
    
    def view_statistics(self):
        """Подробная статистика тренировок"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Основные метрики
        cursor.execute('SELECT COUNT(*) FROM workouts')
        total_workouts = cursor.fetchone()[0]
        
        if total_workouts == 0:
            print("❌ Нет данных для статистики")
            conn.close()
            return
        
        cursor.execute('SELECT SUM(duration_minutes) FROM workouts')
        total_minutes = cursor.fetchone()[0]
        
        cursor.execute('SELECT SUM(calories_burned) FROM workouts')
        total_calories = cursor.fetchone()[0] or 0
        
        cursor.execute('SELECT MIN(date), MAX(date) FROM workouts')
        date_range = cursor.fetchone()
        
        # Статистика по типам тренировок
        cursor.execute('''
            SELECT exercise_type, 
                   COUNT(*) as count,
                   SUM(duration_minutes) as total_duration,
                   SUM(calories_burned) as total_calories,
                   AVG(duration_minutes) as avg_duration,
                   AVG(calories_burned) as avg_calories
            FROM workouts 
            GROUP BY exercise_type
            ORDER BY count DESC
        ''')
        
        type_stats = cursor.fetchall()
        
        print("\n" + "="*60)
        print("ДЕТАЛЬНАЯ СТАТИСТИКА ТРЕНИРОВОК")
        print("="*60)
        
        print(f"📊 ОБЩАЯ СТАТИСТИКА:")
        print(f"   Всего тренировок: {total_workouts}")
        print(f"   Общее время: {total_minutes} минут ({total_minutes/60:.1f} часов)")
        print(f"   Всего сожжено калорий: {total_calories}")
        print(f"   Период: с {date_range[0]} по {date_range[1]}")
        
        print(f"\n📈 СТАТИСТИКА ПО ТИПАМ:")
        for stat in type_stats:
            print(f"\n   {stat[0].upper()}:")
            print(f"     Количество: {stat[1]}")
            print(f"     Общее время: {stat[2]} минут")
            print(f"     Всего калорий: {stat[3] or 0}")
            print(f"     Средняя длительность: {stat[4]:.1f} минут")
            print(f"     Средние калории: {stat[5] or 0:.1f}")
        
        # Эффективность
        if total_minutes > 0:
            efficiency = total_calories / total_minutes
            print(f"\n⚡ Средняя эффективность: {efficiency:.1f} калорий/минуту")
        
        conn.close()
    
    def search_workouts(self, search_term):
        """Умный поиск тренировок"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        search_pattern = f'%{search_term}%'
        
        cursor.execute('''
            SELECT * FROM workouts 
            WHERE exercise_type LIKE ? OR notes LIKE ?
            ORDER BY date DESC
        ''', (search_pattern, search_pattern))
        
        workouts = cursor.fetchall()
        
        print(f"\n🔍 РЕЗУЛЬТАТЫ ПОИСКА: '{search_term}'")
        print("="*50)
        
        if not workouts:
            print("Ничего не найдено")
            conn.close()
            return
        
        print(f"Найдено тренировок: {len(workouts)}")
        
        for workout in workouts:
            workout_date = datetime.strptime(workout[1], "%Y-%m-%d %H:%M:%S")
            formatted_date = workout_date.strftime("%d.%m.%Y %H:%M")
            
            print(f"\n📅 {formatted_date} | 🏃 {workout[2]}")
            print(f"⏱️  {workout[3]} мин | 🔥 {workout[4] or 'N/A'} кал")
            if workout[5]:
                print(f"📝 {workout[5]}")
        
        conn.close()
    
    def get_training_plan_suggestions(self):
        """Генерация предложений по плану тренировок на основе данных"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM workouts')
        total_workouts = cursor.fetchone()[0]
        
        if total_workouts < 3:
            print("❌ Недостаточно данных для рекомендаций")
            conn.close()
            return
        
        # Анализ частоты тренировок
        cursor.execute('''
            SELECT exercise_type, COUNT(*) as frequency
            FROM workouts 
            GROUP BY exercise_type
            ORDER BY frequency DESC
            LIMIT 3
        ''')
        
        popular_types = cursor.fetchall()
        
        # Анализ по дням недели
        cursor.execute('''
            SELECT strftime('%w', date) as day_number,
                   COUNT(*) as workout_count
            FROM workouts
            GROUP BY day_number
            ORDER BY workout_count DESC
        ''')
        
        day_stats = cursor.fetchall()
        days = ['Воскресенье', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота']
        
        print("\n" + "="*50)
        print("ПРЕДЛОЖЕНИЯ ПО ПЛАНУ ТРЕНИРОВОК")
        print("="*50)
        
        print(f"\n🎯 Популярные типы тренировок:")
        for type_info in popular_types:
            print(f"   • {type_info[0]} ({type_info[1]} раз)")
        
        print(f"\n📅 Самые активные дни:")
        for day_stat in day_stats[:3]:  # Топ-3 дня
            day_name = days[int(day_stat[0])]
            print(f"   • {day_name} ({day_stat[1]} тренировок)")
        
        # Рекомендации
        print(f"\n💡 РЕКОМЕНДАЦИИ:")
        print("   1. Продолжайте заниматься популярными видами тренировок")
        print("   2. Добавьте разнообразия в менее активные дни")
        print("   3. Следите за прогрессом в продолжительности тренировок")
        
        conn.close()

def run_viewer_experiment():
    """Вычислительный эксперимент для пользователя"""
    viewer = WorkoutViewer()
    
    print("=== ВЫЧИСЛИТЕЛЬНЫЙ ЭКСПЕРИМЕНТ: ПОЛЬЗОВАТЕЛЬ ===")
    
    print("\n1. Постраничный просмотр тренировок...")
    total_pages = viewer.view_workouts_with_pagination(1, 3)
    
    if total_pages and total_pages > 1:
        print(f"\nВсего страниц: {total_pages}")
    
    print("\n2. Детальная статистика...")
    viewer.view_statistics()
    
    print("\n3. Поиск тренировок...")
    viewer.search_workouts("бег")
    
    print("\n4. Персональные рекомендации...")
    viewer.get_training_plan_suggestions()
    
    print("\n5. Анализ эффективности...")
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    
    # Анализ прогресса по времени
    cursor.execute('''
        SELECT date, duration_minutes 
        FROM workouts 
        ORDER BY date
    ''')
    
    progress_data = cursor.fetchall()
    
    if len(progress_data) >= 2:
        first_duration = progress_data[0][1]
        last_duration = progress_data[-1][1]
        progress = ((last_duration - first_duration) / first_duration) * 100
        
        print(f"\n📈 АНАЛИЗ ПРОГРЕССА:")
        print(f"   Первая тренировка: {first_duration} мин")
        print(f"   Последняя тренировка: {last_duration} мин")
        print(f"   Прогресс: {progress:+.1f}%")
    
    conn.close()

def interactive_viewer_mode():
    """Интерактивный режим для пользователя"""
    viewer = WorkoutViewer()
    
    current_page = 1
    
    while True:
        print("\n" + "="*50)
        print("РЕЖИМ ПОЛЬЗОВАТЕЛЯ - ПРОСМОТР ТРЕНИРОВОК")
        print("="*50)
        print("1 - Просмотр тренировок (постранично)")
        print("2 - Детальная статистика")
        print("3 - Поиск тренировок")
        print("4 - Рекомендации по тренировкам")
        print("5 - Запустить вычислительный эксперимент")
        print("0 - Выход")
        
        choice = input("\nВыберите действие: ").strip()
        
        if choice == '1':
            try:
                page = int(input(f"Номер страницы (по умолчанию {current_page}): ") or current_page)
                per_page = int(input("Количество на странице (по умолчанию 5): ") or "5")
                total_pages = viewer.view_workouts_with_pagination(page, per_page)
                if total_pages:
                    current_page = min(page, total_pages)
            except ValueError:
                print("❌ Некорректный ввод")
        
        elif choice == '2':
            viewer.view_statistics()
        
        elif choice == '3':
            search_term = input("Введите текст для поиска: ").strip()
            if search_term:
                viewer.search_workouts(search_term)
            else:
                print("❌ Поисковый запрос не может быть пустым")
        
        elif choice == '4':
            viewer.get_training_plan_suggestions()
        
        elif choice == '5':
            run_viewer_experiment()
        
        elif choice == '0':
            print("Выход из программы")
            break
        
        else:
            print("❌ Неверный выбор")

if __name__ == "__main__":
    print("👤 ЗАПУСК ПРОГРАММЫ ПОЛЬЗОВАТЕЛЯ")
    print("Режим: ТОЛЬКО ПРОСМОТР")
    
    # Запуск эксперимента
    run_viewer_experiment()
    
    # Интерактивный режим
    print("\n" + "="*50)
    interactive_viewer_mode()