import sys
import os
import sqlite3
import hashlib
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QLineEdit, QTextEdit, QStackedWidget, 
                             QScrollArea, QGridLayout, QMessageBox, QTableWidget, QTableWidgetItem,
                             QHeaderView, QFormLayout, QSpinBox, QFrame, QDialog, QScrollBar, QSizePolicy)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QColor, QFont


COLORS = {
    'primary_bg': '#0f172a',
    'secondary_bg': '#1e293b',
    'accent_green': '#10b981',
    'accent_teal': '#0d9488',
    'text_primary': '#f1f5f9',
    'text_secondary': '#94a3b8',
    'border': '#334155',
    'success': '#22c55e',
    'danger': '#ef4444'
}

def get_db_path():
    """Возвращает путь к файлу базы данных рядом с программой"""
    if getattr(sys, 'frozen', False):
        # Если программа запущена как exe
        base_path = os.path.dirname(sys.executable)
    else:
        # Если запущена как скрипт
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, 'car_dealership.db')

def get_conn():
    """Создает подключение к SQLite базе данных"""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  
    return conn

def init_db():
    """Инициализация базы данных"""
    try:
        conn = get_conn()
        cursor = conn.cursor()

        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'client',
                first_name TEXT,
                last_name TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Таблица клиентов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                first_name TEXT,
                last_name TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                registration_date DATE DEFAULT CURRENT_DATE,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Таблица сотрудников
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                first_name TEXT,
                last_name TEXT,
                position TEXT,
                phone TEXT,
                email TEXT,
                hire_date DATE DEFAULT CURRENT_DATE,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Таблица автомобилей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER NOT NULL,
                vin TEXT UNIQUE NOT NULL,
                color TEXT NOT NULL,
                price REAL NOT NULL,
                status TEXT DEFAULT 'в наличии',
                mileage INTEGER DEFAULT 0,
                description TEXT,
                image_url TEXT,
                quantity INTEGER DEFAULT 1
            )
        ''')

        # Таблица заказов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                car_id INTEGER NOT NULL,
                employee_id INTEGER,
                sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                final_price REAL NOT NULL,
                status TEXT DEFAULT 'оформлен',
                FOREIGN KEY (client_id) REFERENCES clients (id),
                FOREIGN KEY (car_id) REFERENCES cars (id),
                FOREIGN KEY (employee_id) REFERENCES employees (id)
            )
        ''')

        # Таблица отзывов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                order_id INTEGER NOT NULL,
                rating INTEGER NOT NULL,
                comment TEXT NOT NULL,
                review_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients (id),
                FOREIGN KEY (order_id) REFERENCES orders (id)
            )
        ''')

        # Создаем тестовых пользователей если их нет
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            password_hash = hash_password("admin")
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role, first_name, last_name)
                VALUES ('admin', 'admin@autodreams.com', ?, 'employee', 'Админ', 'Системы')
            ''', (password_hash,))

        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'client1'")
        if cursor.fetchone()[0] == 0:
            password_hash = hash_password("123")
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role, first_name, last_name)
                VALUES ('client1', 'client1@autodreams.com', ?, 'client', 'Иван', 'Петров')
            ''', (password_hash,))

        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'client2'")
        if cursor.fetchone()[0] == 0:
            password_hash = hash_password("123")
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role, first_name, last_name)
                VALUES ('client2', 'client2@autodreams.com', ?, 'client', 'Мария', 'Сидорова')
            ''', (password_hash,))

        # Создаем дополнительных тестовых пользователей для отзывов
        test_users = [
            ('alexey', 'alexey@mail.com', 'Алексей', 'Кузнецов'),
            ('ekaterina', 'ekaterina@mail.com', 'Екатерина', 'Иванова'),
            ('dmitry', 'dmitry@mail.com', 'Дмитрий', 'Смирнов'),
            ('olga', 'olga@mail.com', 'Ольга', 'Попова'),
            ('sergey', 'sergey@mail.com', 'Сергей', 'Васильев'),
            ('natalia', 'natalia@mail.com', 'Наталья', 'Петрова'),
            ('mikhail', 'mikhail@mail.com', 'Михаил', 'Соколов'),
            ('anna', 'anna@mail.com', 'Анна', 'Михайлова')
        ]

        for username, email, first_name, last_name in test_users:
            cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
            if cursor.fetchone()[0] == 0:
                password_hash = hash_password("123")
                cursor.execute('''
                    INSERT INTO users (username, email, password_hash, first_name, last_name)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, email, password_hash, first_name, last_name))

        # Создаем сотрудников если их нет
        cursor.execute("SELECT COUNT(*) FROM employees")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO employees (first_name, last_name, position, phone, email)
                VALUES ('Ильяс', 'Менеджер', 'Продавец-консультант', '+7-999-000-00-00', 'manager@autodreams.com')
            ''')

        # Создаем клиентов для пользователей
        cursor.execute("SELECT id, username FROM users WHERE role = 'client'")
        clients_data = cursor.fetchall()
        
        for user_id, username in clients_data:
            cursor.execute("SELECT COUNT(*) FROM clients WHERE user_id = ?", (user_id,))
            if cursor.fetchone()[0] == 0:
                cursor.execute('''
                    INSERT INTO clients (user_id, first_name, last_name, phone, email)
                    SELECT id, first_name, last_name, '+7-999-000-00-00', email 
                    FROM users WHERE id = ?
                ''', (user_id,))

        # Создаем тестовые заказы если их нет (но без автомобилей пока)
        cursor.execute("SELECT COUNT(*) FROM orders")
        if cursor.fetchone()[0] == 0:
            # Получаем ID клиентов
            cursor.execute("SELECT id FROM clients LIMIT 5")
            client_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM employees LIMIT 1")
            employee_id = cursor.fetchone()[0]
            
            # Создаем несколько тестовых автомобилей ТОЛЬКО для отзывов
            test_cars_for_reviews = [
                ('Toyota', 'Camry', 2023, 'JTNBE46KX83012345', 'Черный', 3300000),
                ('BMW', 'X5', 2022, 'WBAKS01040C12346', 'Белый', 7200000),
                ('Honda', 'Civic', 2023, '2HGFA16587H123457', 'Серый', 2500000),
                ('Mercedes', 'E-Class', 2023, 'W1K1770841V123458', 'Синий', 6800000),
                ('Audi', 'A4', 2023, 'WAUZZZ8KZNA123459', 'Красный', 4200000)
            ]
            
            # Добавляем тестовые автомобили для отзывов
            car_ids = []
            for brand, model, year, vin, color, price in test_cars_for_reviews:
                cursor.execute('''
                    INSERT INTO cars (brand, model, year, vin, color, price, status)
                    VALUES (?, ?, ?, ?, ?, ?, 'продан')
                ''', (brand, model, year, vin, color, price))
                car_ids.append(cursor.lastrowid)
            
            # Создаем заказы для отзывов
            for i in range(min(5, len(client_ids), len(car_ids))):
                client_id = client_ids[i % len(client_ids)]
                car_id = car_ids[i % len(car_ids)]
                
                cursor.execute('''
                    INSERT INTO orders (client_id, car_id, employee_id, final_price)
                    VALUES (?, ?, ?, ?)
                ''', (client_id, car_id, employee_id, price))

        # Создаем 10 тестовых отзывов если их нет
        cursor.execute("SELECT COUNT(*) FROM reviews")
        if cursor.fetchone()[0] == 0:
            # Получаем ID клиентов и заказов
            cursor.execute("SELECT id FROM clients LIMIT 10")
            client_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM orders LIMIT 10")
            order_ids = [row[0] for row in cursor.fetchall()]
            
            test_reviews = [
                (5, "Отличный сервис! Менеджер был очень внимателен, все документы оформили быстро. Машина в идеальном состоянии."),
                (4, "Хороший автомобиль, но доставка заняла немного больше времени чем обещали. В целом доволен покупкой."),
                (5, "Прекрасный опыт покупки! Персонал профессиональный, автомобиль соответствует описанию. Рекомендую!"),
                (5, "Купил Toyota Camry - просто восторг! Расход топлива экономичный, комфорт на высшем уровне. Спасибо!"),
                (4, "Немного дороговато, но качество обслуживания компенсирует. Машина отличная, проблем нет."),
                (5, "Быстрая обработка заказа, вежливый персонал. BMW X5 - мечта сбылась! Обслуживание на 5+"),
                (3, "Есть небольшие недочеты по комплектации, но в целом нормально. Сервис средний."),
                (5, "Лучший автосалон в городе! Помогли с trade-in, дали хорошую скидку. Mercedes - это любовь!"),
                (4, "Хороший выбор автомобилей. Цены адекватные. Консультант подробно все объяснил."),
                (5, "Потрясающий сервис! От консультации до получения ключей - все четко и профессионально. Honda Civic - лучший!")
            ]
            
            for i, (rating, comment) in enumerate(test_reviews):
                if i < len(client_ids) and i < len(order_ids):
                    cursor.execute('''
                        INSERT INTO reviews (client_id, order_id, rating, comment)
                        VALUES (?, ?, ?, ?)
                    ''', (client_ids[i], order_ids[i], rating, comment))

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        print(f"Ошибка инициализации БД: {e}")
        return False

def hash_password(password: str) -> str:
    """Хеширование пароля"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verify_password(password: str, stored_hash: str) -> bool:
    """Проверка пароля"""
    return hash_password(password) == stored_hash

def create_user(username: str, email: str, password: str, first_name: str, last_name: str):
    """Создание нового пользователя"""
    try:
        conn = get_conn()
        cursor = conn.cursor()

        # Проверяем существование пользователя
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if cursor.fetchone():
            raise Exception("Пользователь с таким логином или email уже существует")

        password_hash = hash_password(password)

        # Создаем пользователя
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, first_name, last_name)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, password_hash, first_name, last_name))

        user_id = cursor.lastrowid

        # Создаем запись клиента
        cursor.execute('''
            INSERT INTO clients (user_id, first_name, last_name, phone, email)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, first_name, last_name, '+7-000-000-00-00', email))

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        raise Exception(f"Ошибка при создании пользователя: {str(e)}")

def find_user_by_login_or_email(login: str):
    """Поиск пользователя по логину или email"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, email, password_hash, role, first_name, last_name
            FROM users
            WHERE username = ? OR email = ?
        ''', (login, login))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            'id': row[0],
            'username': row[1],
            'email': row[2],
            'password_hash': row[3],
            'role': row[4],
            'first_name': row[5],
            'last_name': row[6]
        }

    except Exception as e:
        print(f"Ошибка поиска пользователя: {e}")
        return None



def get_all_cars():
    """Получение всех автомобилей"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cars ORDER BY brand, model")
        rows = cursor.fetchall()
        conn.close()
        
        cars = []
        for row in rows:
            cars.append(dict(row))
        return cars
    except Exception as e:
        raise Exception(f"Не удалось загрузить автомобили: {str(e)}")

def get_available_cars():
    """Получение доступных автомобилей"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cars WHERE status = 'в наличии' ORDER BY brand, model")
        rows = cursor.fetchall()
        conn.close()
        
        cars = []
        for row in rows:
            cars.append(dict(row))
        return cars
    except Exception as e:
        raise Exception(f"Не удалось загрузить доступные автомобили: {str(e)}")

def get_car_by_id(car_id: int):
    """Получение автомобиля по ID"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cars WHERE id = ?", (car_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        return dict(row)
    except Exception as e:
        raise Exception(f"Ошибка при загрузке автомобиля: {e}")

def add_car(brand, model, year, vin, color, price, mileage):
    """Добавление автомобиля"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO cars (brand, model, year, vin, color, price, mileage)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (brand, model, year, vin, color, price, mileage))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        raise Exception(f"Ошибка при добавлении автомобиля: {e}")

def update_car(car_id, brand, model, year, vin, color, price, mileage):
    """Обновление автомобиля"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE cars
            SET brand=?, model=?, year=?, vin=?, color=?, price=?, mileage=?
            WHERE id=?
        ''', (brand, model, year, vin, color, price, mileage, car_id))
        conn.commit()
        conn.close()
    except Exception as e:
        raise Exception(f"Ошибка при обновлении автомобиля: {e}")

def delete_car(car_id):
    """Удаление автомобиля"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cars WHERE id = ?", (car_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        raise Exception(f"Ошибка при удалении автомобиля: {e}")

def get_or_create_client_for_user(user_id: int, username: str) -> int:
    """Получение или создание клиента для пользователя"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        # Ищем существующего клиента
        cursor.execute("SELECT id FROM clients WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            conn.close()
            return row[0]
            
        # Если клиента нет, создаем его
        cursor.execute("SELECT first_name, last_name, email FROM users WHERE id = ?", (user_id,))
        user_data = cursor.fetchone()
        
        if user_data:
            first_name, last_name, email = user_data
        else:
            first_name, last_name, email = username, username, f"{username}@autodreams.com"
            
        cursor.execute('''
            INSERT INTO clients (user_id, first_name, last_name, phone, email)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, first_name, last_name, '+7-000-000-00-00', email))
        
        client_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return client_id
        
    except Exception as e:
        raise Exception(f"Ошибка при получении клиента: {e}")

def get_available_employee():
    """Получение доступного сотрудника"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM employees ORDER BY id LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return row[0]
        else:
            # Создаем сотрудника по умолчанию если нет ни одного
            conn = get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO employees (first_name, last_name, position, phone, email)
                VALUES ('Авто', 'Менеджер', 'Продавец', '+7-999-000-00-00', 'manager@autodreams.com')
            ''')
            employee_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return employee_id
    except Exception:
        return 1

def create_order(client_id: int, car_id: int, employee_id: int, final_price: float):
    """Создание заказа"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        # Создаем заказ
        cursor.execute('''
            INSERT INTO orders (client_id, car_id, employee_id, final_price)
            VALUES (?, ?, ?, ?)
        ''', (client_id, car_id, employee_id, final_price))
        
        # Обновляем статус автомобиля
        cursor.execute("UPDATE cars SET status = 'продан' WHERE id = ?", (car_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        raise Exception(f"Ошибка при создании заказа: {e}")

def get_client_orders(client_id: int):
    """Получение заказов клиента"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.id, c.brand, c.model, c.vin, o.final_price, o.sale_date
            FROM orders o
            JOIN cars c ON o.car_id = c.id
            WHERE o.client_id = ?
            ORDER BY o.sale_date DESC
        ''', (client_id,))
        rows = cursor.fetchall()
        conn.close()
        
        orders = []
        for row in rows:
            orders.append(dict(row))
        return orders
    except Exception as e:
        raise Exception(f"Ошибка при загрузке заказов: {e}")

def get_all_orders():
    """Получение всех заказов"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                o.id,
                cl.first_name || ' ' || cl.last_name as client_name,
                c.brand,
                c.model,
                o.final_price,
                o.sale_date,
                e.first_name || ' ' || e.last_name as employee_name
            FROM orders o
            JOIN clients cl ON o.client_id = cl.id
            JOIN cars c ON o.car_id = c.id
            JOIN employees e ON o.employee_id = e.id
            ORDER BY o.sale_date DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        orders = []
        for row in rows:
            orders.append(dict(row))
        return orders
    except Exception as e:
        raise Exception(f"Ошибка при загрузке всех заказов: {e}")

def add_review(client_id: int, order_id: int, rating: int, comment: str):
    """Добавление отзыва"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        # Проверяем существование заказа
        cursor.execute("SELECT id FROM orders WHERE id = ? AND client_id = ?", (order_id, client_id))
        if not cursor.fetchone():
            raise Exception("Этот заказ не принадлежит вам или не существует")
            
        # Проверяем существование отзыва
        cursor.execute("SELECT id FROM reviews WHERE order_id = ? AND client_id = ?", (order_id, client_id))
        if cursor.fetchone():
            raise Exception("Вы уже оставляли отзыв на этот заказ")
            
        # Добавляем отзыв
        cursor.execute('''
            INSERT INTO reviews (client_id, order_id, rating, comment)
            VALUES (?, ?, ?, ?)
        ''', (client_id, order_id, rating, comment))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        raise Exception(f"Ошибка при добавлении отзыва: {e}")

def get_client_reviews(client_id=None):
    """Получение отзывов"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        if client_id:
            cursor.execute('''
                SELECT r.order_id, r.rating, r.comment, r.review_date, 
                       cl.first_name || ' ' || cl.last_name as client_name
                FROM reviews r
                JOIN clients cl ON r.client_id = cl.id
                WHERE r.client_id = ?
                ORDER BY r.review_date DESC
            ''', (client_id,))
        else:
            cursor.execute('''
                SELECT r.order_id, r.rating, r.comment, r.review_date, 
                       cl.first_name || ' ' || cl.last_name as client_name
                FROM reviews r
                JOIN clients cl ON r.client_id = cl.id
                ORDER BY r.review_date DESC
            ''')
            
        rows = cursor.fetchall()
        conn.close()
        
        reviews = []
        for row in rows:
            reviews.append(dict(row))
        return reviews
    except Exception as e:
        raise Exception(f"Ошибка при загрузке отзывов: {e}")

def get_car_quantity(car_id: int) -> int:
    """Получение количества автомобилей"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT quantity FROM cars WHERE id = ?
        ''', (car_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return result[0]
        return 0
    except Exception:
        return 0

def add_car_quantity(brand: str, model: str, quantity: int):
    """Добавление количества автомобилей"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        import random
        import time
        
        added_count = 0
        for i in range(quantity):
            try:
                base_vin = f"{brand[:3]}{model[:3]}"
                timestamp = str(int(time.time() * 1000))[-6:]
                random_part = str(random.randint(1000, 9999))
                unique_vin = base_vin + timestamp + random_part
                vin = unique_vin[:17]
                
                # Получаем данные существующего автомобиля для цены и года
                cursor.execute("SELECT price, year FROM cars WHERE brand = ? AND model = ? LIMIT 1", (brand, model))
                existing_car = cursor.fetchone()
                
                if existing_car:
                    price = existing_car[0]
                    year = existing_car[1]
                else:
                    price = 3000000
                    year = 2023
                    
                cursor.execute('''
                    INSERT INTO cars (brand, model, year, vin, color, price, mileage)
                    VALUES (?, ?, ?, ?, 'Разные цвета', ?, 0)
                ''', (brand, model, year, vin, price))
                added_count += 1
                
            except sqlite3.IntegrityError:
                # Пропускаем если VIN не уникален
                continue
            except Exception as e:
                raise e
                
        conn.commit()
        conn.close()
        return added_count
    except Exception as e:
        raise Exception(f"Ошибка при добавлении автомобилей: {e}")



class Line(QFrame):
    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Sunken)
        self.setStyleSheet(f"background-color: {COLORS['accent_green']}; margin: 10px 0;")

class LoginPage(QWidget):
    def __init__(self, on_login_success, go_register):
        super().__init__()
        self.on_login_success = on_login_success
        self.go_register = go_register
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("AUTO DREAMS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 48px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        subtitle = QLabel("ПРЕМИАЛЬНЫЕ АВТОМОБИЛИ")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            font-size: 20px;
            color: {COLORS['accent_teal']};
            margin-bottom: 40px;
            font-family: 'Segoe UI';
        """)
        
        form_container = QWidget()
        form_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 15px;
            padding: 40px;
        """)
        form_layout = QVBoxLayout(form_container)
        
        form_title = QLabel("ВХОД В СИСТЕМУ")
        form_title.setAlignment(Qt.AlignCenter)
        form_title.setStyleSheet(f"""
            font-size: 24px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Логин или Email")
        self.username_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                padding: 15px;
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                font-size: 16px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus {{
                border-color: {COLORS['accent_green']};
            }}
        """)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                padding: 15px;
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                font-size: 16px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus {{
                border-color: {COLORS['accent_green']};
            }}
        """)
        
        btn_login = QPushButton("🚀 ВОЙТИ")
        btn_login.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 15px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_login.clicked.connect(self.login)
        
        btn_register = QPushButton("📝 РЕГИСТРАЦИЯ")
        btn_register.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['accent_green']};
                border: 2px solid {COLORS['accent_green']};
                padding: 15px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 10px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
        """)
        btn_register.clicked.connect(self.go_register)
        
        info_label = QLabel("🔑 Тестовые пользователи:\nСотрудник: admin/admin\nКлиенты: client1/123, client2/123")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 14px;
            margin-top: 20px;
            font-family: 'Segoe UI';
            background-color: {COLORS['primary_bg']};
            padding: 15px;
            border-radius: 8px;
            border: 1px solid {COLORS['border']};
        """)
        
        form_layout.addWidget(form_title)
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(btn_login)
        form_layout.addWidget(btn_register) 
        form_layout.addWidget(info_label)
        
        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(form_container)
        layout.addStretch()

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
    
        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return
        
        try:
            user = find_user_by_login_or_email(username)
        
            if user and verify_password(password, user['password_hash']):
                self.on_login_success(user)
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка подключения к базе данных:\n{str(e)}")



class CarCard(QWidget):
    def __init__(self, car, user, on_buy_callback):
        super().__init__()
        self.car = car
        self.user = user
        self.on_buy_callback = on_buy_callback
        self.setup_ui()

    def setup_ui(self):
        self.setFixedSize(320, 420)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['secondary_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                margin: 8px;
            }}
            QWidget:hover {{
                border-color: {COLORS['accent_green']};
                background-color: #1e2130;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        image_label = QLabel()
        image_label.setFixedSize(296, 160)
        image_label.setAlignment(Qt.AlignCenter)
        image_label.setStyleSheet(f"""
            QLabel {{
                background-color: {COLORS['primary_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                color: {COLORS['text_primary']};
            }}
        """)
        
        pixmap = self.load_car_image()
        if pixmap and not pixmap.isNull():
            pixmap = pixmap.scaled(290, 155, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            image_label.setPixmap(pixmap)
        else:
            image_label.setText(f"🚗\n{self.car['brand']}\n{self.car['model']}")
            image_label.setStyleSheet(f"""
                QLabel {{
                    background-color: {COLORS['primary_bg']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 8px;
                    color: {COLORS['accent_green']};
                    font-size: 14px;
                    font-weight: bold;
                    font-family: 'Segoe UI';
                }}
            """)

        title_label = QLabel(f"{self.car['brand']} {self.car['model']}")
        title_label.setStyleSheet(f"""
            color: {COLORS['text_primary']}; 
            font-size: 16px; 
            font-weight: bold;
            margin-top: 5px;
            font-family: 'Segoe UI';
        """)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setWordWrap(True)

        vin_label = QLabel(f"VIN: {self.car['vin'][:8]}...")
        vin_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 10px; font-family: 'Segoe UI';")
        vin_label.setAlignment(Qt.AlignCenter)

        price_label = QLabel(f"{self.car['price']:,.0f} ₽")
        price_label.setStyleSheet(f"""
            color: {COLORS['accent_green']}; 
            font-size: 18px; 
            font-weight: bold;
            margin: 5px 0;
            font-family: 'Segoe UI';
            background-color: {COLORS['primary_bg']};
            border-radius: 6px;
            padding: 6px;
            border: 1px solid {COLORS['border']};
        """)
        price_label.setAlignment(Qt.AlignCenter)

        quantity = self.car.get('quantity', 1)
        if quantity is None:
            quantity = 0
        status_label = QLabel(f"В наличии: {quantity} шт." if quantity > 0 else "НЕТ В НАЛИЧИИ")
        status_color = COLORS['success'] if quantity > 0 else COLORS['danger']
        status_label.setStyleSheet(f"color: {status_color}; font-size: 12px; font-weight: bold; font-family: 'Segoe UI';")
        status_label.setAlignment(Qt.AlignCenter)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        
        btn_details = QPushButton("🔍")
        btn_details.setToolTip("Подробнее")
        btn_details.setFixedSize(40, 35)
        btn_details.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['accent_green']};
                border: 1px solid {COLORS['accent_green']};
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
        """)
        btn_details.clicked.connect(self.show_details)

        btn_buy = QPushButton("КУПИТЬ" if quantity > 0 else "НЕТ В НАЛИЧИИ")
        btn_buy.setEnabled(quantity > 0)
        btn_buy.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
            QPushButton:disabled {{
                background-color: {COLORS['border']};
                color: {COLORS['text_secondary']};
            }}
        """)
        if quantity > 0:
            btn_buy.clicked.connect(self.buy_car)

        buttons_layout.addWidget(btn_details)
        buttons_layout.addWidget(btn_buy)

        layout.addWidget(image_label)
        layout.addWidget(title_label)
        layout.addWidget(vin_label)
        layout.addWidget(price_label)
        layout.addWidget(status_label)
        layout.addLayout(buttons_layout)

    def load_car_image(self):
        """Загружаем изображение автомобиля по названию из папки"""
        try:
            images_path = os.path.join(os.path.dirname(__file__), "images")
            
            brand = self.car['brand']
            model = self.car['model']
            
            filename = f"{brand}_{model}.jpg"
            image_path = os.path.join(images_path, filename)
            
            if os.path.exists(image_path):
                return QPixmap(image_path)
            
            alternative_names = [
                f"{brand}_{model}.jpg",
                f"{brand}_{model}.png", 
                f"{brand}_{model}.jpeg",
                "default_car.jpg"
            ]
            
            for name in alternative_names:
                path = os.path.join(images_path, name)
                if os.path.exists(path):
                    return QPixmap(path)
            
            return None
                
        except Exception:
            return None

    def show_details(self):
        quantity = self.car.get('quantity', 1)
        msg = QMessageBox()
        msg.setWindowTitle(f"🚗 {self.car['brand']} {self.car['model']}")
        msg.setText(f"""
<b style='color: {COLORS['accent_green']};'>ДЕТАЛЬНАЯ ИНФОРМАЦИЯ:</b>

<b>Марка:</b> {self.car['brand']}
<b>Модель:</b> {self.car['model']}
<b>Год:</b> {self.car.get('year', '2024')}
<b>Цвет:</b> {self.car.get('color', 'Не указан')}
<b>VIN:</b> {self.car['vin']}
<b>Пробег:</b> {self.car.get('mileage', 0):,} км
<b>Цена:</b> {self.car['price']:,.0f} ₽
<b>В наличии:</b> {quantity} шт.

<b>Описание:</b>
{self.get_car_description()}
        """)
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                font-family: 'Segoe UI';
            }}
            QMessageBox QLabel {{
                color: {COLORS['text_primary']};
                font-size: 14px;
            }}
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-family: 'Segoe UI';
                min-width: 80px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        msg.exec()

    def get_car_description(self):
        descriptions = {
            'Toyota Camry': 'Стильный седан • Надежность • Комфорт • Экономичный расход',
            'Toyota Corolla': 'Компактный седан • Экономичность • Надежность • Безопасность',
            'Honda Civic': 'Спортивный седан • Динамика • Качество • Технологии',
            'BMW X5': 'Премиальный внедорожник • Динамика • Роскошь • Технологии',
            'BMW 3 Series': 'Бизнес-седан • Спортивный характер • Комфорт • Качество',
            'Mercedes E-Class': 'Бизнес-класс • Комфорт • Инновации • Качество',
            'Audi A4': 'Премиум седан • Стиль • Технологии • Качество',
            'Ford Focus': 'Компактный хэтчбек • Практичность • Экономичность • Надежность',
            'Hyundai Tucson': 'Современный дизайн • Гарантия • Оснащение • Экономичность',
            'Kia Sportage': 'Стильный кроссовер • Цена/Качество • Гарантия • Комфорт'
        }
        
        key = f"{self.car['brand']} {self.car['model']}"
        return descriptions.get(key, "Качественный автомобиль • Надёжность • Комфорт • Безопасность")

    def buy_car(self):
        quantity = self.car.get('quantity', 1)
        if quantity <= 0:
            QMessageBox.warning(self, "Внимание", "Этот автомобиль закончился.")
            return
        
        reply = QMessageBox()
        reply.setWindowTitle("🎯 ПОДТВЕРЖДЕНИЕ ПОКУПКИ")
        reply.setText(f"""
    <b style='color: {COLORS['accent_green']};'>ПОДТВЕРДИТЕ ПОКУПКУ:</b>

    {self.car['brand']} {self.car['model']}

    <b>ЦЕНА: {self.car['price']:,.0f} ₽</b>
    <b>В наличии: {quantity} шт.</b>
        """)
        reply.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        reply.setDefaultButton(QMessageBox.No)
        reply.setStyleSheet(f"""
            QMessageBox {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                font-family: 'Segoe UI';
            }}
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-family: 'Segoe UI';
                min-width: 80px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        
        result = reply.exec()
        
        if result == QMessageBox.Yes:
            try:
                client_id = get_or_create_client_for_user(self.user['id'], self.user['username'])
                employee_id = get_available_employee()
                
                create_order(client_id, self.car['id'], employee_id, self.car['price'])
                
                success_msg = QMessageBox()
                success_msg.setWindowTitle("🎉 ПОЗДРАВЛЕНИЯ!")
                success_msg.setText(f"""
    <b style='color: {COLORS['accent_green']};'>ПОКУПКА УСПЕШНО ОФОРМЛЕНА!</b>

    {self.car['brand']} {self.car['model']}

    <b>ЦЕНА: {self.car['price']:,.0f} ₽</b>

    📅 Доставка: 3 рабочих дня
    📞 Менеджер свяжется в течение 1 часа

    Спасибо за покупку! 🚗✨
                """)
                success_msg.setStyleSheet(f"""
                    QMessageBox {{
                        background-color: {COLORS['secondary_bg']};
                        color: {COLORS['text_primary']};
                        border: 2px solid {COLORS['accent_green']};
                        border-radius: 12px;
                        font-family: 'Segoe UI';
                    }}
                    QPushButton {{
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                            stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                        color: {COLORS['text_primary']};
                        border: none;
                        padding: 8px 16px;
                        border-radius: 6px;
                        font-weight: bold;
                        font-family: 'Segoe UI';
                    }}
                """)
                success_msg.exec()
                
                self.on_buy_callback()
                
            except Exception as e:
                QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось оформить покупку: {str(e)}")

class ClientMainMenuPage(QWidget):
    def __init__(self, user, logout_callback):
        super().__init__()
        self.user = user
        self.logout_callback = logout_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 20, 40, 20)
        
        title = QLabel("AUTO DREAMS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 42px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        subtitle = QLabel("ПРЕМИАЛЬНЫЕ АВТОМОБИЛИ")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            font-size: 20px;
            color: {COLORS['accent_teal']};
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        
        welcome_text = f"ДОБРО ПОЖАЛОВАТЬ, {self.user['first_name']} {self.user['last_name']}!"
        welcome = QLabel(welcome_text)
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setStyleSheet(f"""
            font-size: 18px;
            color: {COLORS['text_secondary']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        menu_container = QWidget()
        menu_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 15px;
            padding: 30px;
        """)
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setAlignment(Qt.AlignCenter)
        menu_layout.setSpacing(15)
        
        menu_label = QLabel("ГЛАВНОЕ МЕНЮ")
        menu_label.setAlignment(Qt.AlignCenter)
        menu_label.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        btn_assortment = self.create_menu_button("📦 АССОРТИМЕНТ АВТОМОБИЛЕЙ")
        btn_orders = self.create_menu_button("📋 МОИ ЗАКАЗЫ")
        btn_reviews = self.create_menu_button("⭐ ОСТАВИТЬ ОТЗЫВ")
        btn_my_reviews = self.create_menu_button("📝 ОТЗЫВЫ КЛИЕНТОВ")
        btn_exit = self.create_menu_button("🚪 ВЫХОД")
        
        btn_assortment.clicked.connect(self.show_assortment)
        btn_orders.clicked.connect(self.show_orders)
        btn_reviews.clicked.connect(self.show_reviews)
        btn_my_reviews.clicked.connect(self.show_my_reviews)
        btn_exit.clicked.connect(self.logout_callback)
        
        menu_layout.addWidget(btn_assortment)
        menu_layout.addWidget(btn_orders)
        menu_layout.addWidget(btn_reviews)
        menu_layout.addWidget(btn_my_reviews)
        menu_layout.addWidget(btn_exit)
        
        instruction_frame = QFrame()
        instruction_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['secondary_bg']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                margin-top: 30px;
                padding: 20px;
            }}
        """)
        
        instruction_layout = QVBoxLayout(instruction_frame)
        
        instruction_title = QLabel("ИНСТРУКЦИЯ")
        instruction_title.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        instruction_text = QLabel(
            "• АССОРТИМЕНТ - просмотр и покупка автомобилей\n"
            "• МОИ ЗАКАЗЫ - история ваших покупок\n"  
            "• ОСТАВИТЬ ОТЗЫВ - написать отзыв о покупке\n"
            "• ОТЗЫВЫ КЛИЕНТОВ - просмотр отзывов всех клиентов\n"
            "• ВЫХОД - возврат к окну авторизации"
        )
        instruction_text.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; line-height: 1.5; font-family: 'Segoe UI';")
        
        instruction_layout.addWidget(instruction_title)
        instruction_layout.addWidget(instruction_text)
        
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addWidget(welcome)
        main_layout.addWidget(Line())
        main_layout.addWidget(menu_label)
        main_layout.addWidget(menu_container, 1)
        main_layout.addWidget(instruction_frame)
        main_layout.addStretch()

    def create_menu_button(self, text):
        button = QPushButton(text)
        button.setMinimumSize(350, 60)  
        button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 20px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                margin: 5px 0;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        return button

    def show_assortment(self):
        self.parent().parent().show_car_catalog()
    
    def show_orders(self):
        self.parent().parent().show_orders_page()
    
    def show_reviews(self):
        self.parent().parent().show_reviews_page()
    
    def show_my_reviews(self):
        self.parent().parent().show_my_reviews_page()

class EmployeeMainMenuPage(QWidget):
    def __init__(self, user, logout_callback):
        super().__init__()
        self.user = user
        self.logout_callback = logout_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 20, 40, 20)
        
        title = QLabel("AUTO DREAMS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 42px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        subtitle = QLabel("ПАНЕЛЬ СОТРУДНИКА")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            font-size: 20px;
            color: {COLORS['accent_teal']};
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        
        welcome_text = f"ДОБРО ПОЖАЛОВАТЬ, {self.user['first_name']} {self.user['last_name']}!"
        welcome = QLabel(welcome_text)
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setStyleSheet(f"""
            font-size: 18px;
            color: {COLORS['text_secondary']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        menu_container = QWidget()
        menu_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 15px;
            padding: 30px;
        """)
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setAlignment(Qt.AlignCenter)
        menu_layout.setSpacing(15)
        
        menu_label = QLabel("ПАНЕЛЬ УПРАВЛЕНИЯ")
        menu_label.setAlignment(Qt.AlignCenter)
        menu_label.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        btn_manage_stock = self.create_menu_button("📦 УПРАВЛЕНИЕ ЗАПАСАМИ")
        btn_view_orders = self.create_menu_button("📋 ВСЕ ЗАКАЗЫ")
        btn_realtime_stats = self.create_menu_button("📊 СТАТИСТИКА")
        btn_exit = self.create_menu_button("🚪 ВЫХОД")
        
        btn_manage_stock.clicked.connect(self.show_manage_stock)
        btn_view_orders.clicked.connect(self.show_all_orders)
        btn_realtime_stats.clicked.connect(self.show_realtime_stats)
        btn_exit.clicked.connect(self.logout_callback)
        
        menu_layout.addWidget(btn_manage_stock)
        menu_layout.addWidget(btn_view_orders)
        menu_layout.addWidget(btn_realtime_stats)
        menu_layout.addWidget(btn_exit)
        
        instruction_frame = QFrame()
        instruction_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['secondary_bg']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                margin-top: 30px;
                padding: 20px;
            }}
        """)
        
        instruction_layout = QVBoxLayout(instruction_frame)
        
        instruction_title = QLabel("ИНСТРУКЦИЯ СОТРУДНИКА")
        instruction_title.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        instruction_text = QLabel(
            "• УПРАВЛЕНИЕ ЗАПАСАМИ - добавление автомобилей в наличии\n"
            "• ВСЕ ЗАКАЗЫ - просмотр всех заказов клиентов\n"  
            "• СТАТИСТИКА - актуальные данные о продажах\n"
            "• ВЫХОД - возврат к окну авторизации"
        )
        instruction_text.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; line-height: 1.5; font-family: 'Segoe UI';")
        
        instruction_layout.addWidget(instruction_title)
        instruction_layout.addWidget(instruction_text)
        
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addWidget(welcome)
        main_layout.addWidget(Line())
        main_layout.addWidget(menu_label)
        main_layout.addWidget(menu_container, 1)
        main_layout.addWidget(instruction_frame)
        main_layout.addStretch()

    def create_menu_button(self, text):
        button = QPushButton(text)
        button.setMinimumSize(350, 60)  
        button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 20px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                margin: 5px 0;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        return button

    def show_manage_stock(self):
        self.parent().parent().show_manage_stock_page()
    
    def show_all_orders(self):
        self.parent().parent().show_all_orders_page()
    
    def show_realtime_stats(self):
        self.parent().parent().show_realtime_stats_page()

class ManageStockPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("УПРАВЛЕНИЕ ЗАПАСАМИ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        available_cars = [
            {"brand": "Audi", "model": "A5", "year": 2023, "price": 4200000},
            {"brand": "BMW", "model": "M5", "year": 2023, "price": 8500000},
            {"brand": "Hyundai", "model": "Creta", "year": 2023, "price": 1800000},
            {"brand": "Kia", "model": "Rio", "year": 2023, "price": 1200000},
            {"brand": "Lada", "model": "Niva", "year": 2023, "price": 800000},
            {"brand": "Mercedes", "model": "Benz CLS 63 AMG", "year": 2023, "price": 9500000},
            {"brand": "Nissan", "model": "Qashqai", "year": 2023, "price": 2200000},
            {"brand": "Skoda", "model": "Octavia", "year": 2023, "price": 1600000},
            {"brand": "Toyota", "model": "Land Cruiser", "year": 2023, "price": 6500000},
            {"brand": "Volkswagen", "model": "Tiguan", "year": 2023, "price": 2400000}
        ]
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
        """)
        
        container = QWidget()
        container_layout = QVBoxLayout(container)
        
        for car in available_cars:
            car_widget = self.create_car_stock_widget(car)
            container_layout.addWidget(car_widget)
        
        container_layout.addStretch()
        scroll_area.setWidget(container)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(scroll_area)
        layout.addWidget(btn_back)

    def create_car_stock_widget(self, car):
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['secondary_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                margin: 5px;
                padding: 15px;
            }}
        """)
        
        layout = QHBoxLayout(widget)
        
        info_layout = QVBoxLayout()
        title_label = QLabel(f"{car['brand']} {car['model']} {car['year']}")
        title_label.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 16px; font-weight: bold;")
        
        price_label = QLabel(f"{car['price']:,.0f} ₽")
        price_label.setStyleSheet(f"color: {COLORS['accent_green']}; font-size: 14px;")
        
        image_layout = QHBoxLayout()
        image_label = QLabel("Файл изображения:")
        image_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        
        image_input = QLineEdit()
        image_input.setPlaceholderText(f"{car['brand']}_{car['model']}.jpg")
        image_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
                padding: 5px;
                font-size: 12px;
            }}
        """)
        
        image_layout.addWidget(image_label)
        image_layout.addWidget(image_input)
        
        info_layout.addWidget(title_label)
        info_layout.addWidget(price_label)
        info_layout.addLayout(image_layout)
        
        quantity_layout = QHBoxLayout()
        quantity_label = QLabel("Количество:")
        quantity_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        
        quantity_spin = QSpinBox()
        quantity_spin.setRange(1, 100)
        quantity_spin.setValue(1)
        quantity_spin.setStyleSheet(f"""
            QSpinBox {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
                padding: 5px;
            }}
        """)
        
        quantity_layout.addWidget(quantity_label)
        quantity_layout.addWidget(quantity_spin)
        quantity_layout.addStretch()
        
        info_layout.addLayout(quantity_layout)
        
        btn_add = QPushButton("➕ ДОБАВИТЬ")
        btn_add.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 8px 15px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        
        def add_car_stock():
            quantity = quantity_spin.value()
            image_filename = image_input.text().strip() or f"{car['brand']}_{car['model']}.jpg"
            
            images_path = os.path.join(os.path.dirname(__file__), "images")
            image_path = os.path.join(images_path, image_filename)
            
            if not os.path.exists(image_path):
                QMessageBox.warning(self, "⚠️ ВНИМАНИЕ", 
                                f"Файл '{image_filename}' не найден в папке images!\n"
                                f"Автомобиль будет добавлен без изображения.")
            
            try:
                import random
                import time
                
                added_count = 0
                errors = []
                
                for i in range(quantity):
                    try:
                        base_vin = f"{car['brand'][:3]}{car['model'][:3]}"
                        timestamp = str(int(time.time() * 1000))[-6:]
                        random_part = str(random.randint(1000, 9999))
                        unique_vin = base_vin + timestamp + random_part
                        vin = unique_vin[:17]
                        
                        add_car(
                            car['brand'], 
                            car['model'], 
                            car['year'], 
                            vin,
                            "Разные цвета", 
                            car['price'], 
                            0
                        )
                        added_count += 1
                        
                    except Exception as e:
                        if "UNIQUE KEY" in str(e) or "повторяющийся ключ" in str(e):
                            continue
                        else:
                            errors.append(str(e))
                
                if added_count > 0:
                    if errors:
                        QMessageBox.information(self, "✅ УСПЕХ (с предупреждениями)", 
                                            f"Добавлено {added_count} автомобилей {car['brand']} {car['model']}!\n\n"
                                            f"Некоторые ошибки:\n" + "\n".join(errors[:3]))
                    else:
                        QMessageBox.information(self, "✅ УСПЕХ", 
                                            f"Добавлено {added_count} автомобилей {car['brand']} {car['model']}!")
                else:
                    QMessageBox.critical(self, "❌ ОШИБКА", 
                                    f"Не удалось добавить ни одного автомобиля:\n" + "\n".join(errors[:3]))
                
                quantity_spin.setValue(1)
                image_input.clear()
                
            except Exception as e:
                QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось добавить автомобили: {str(e)}")
        
        btn_add.clicked.connect(add_car_stock)
        
        layout.addLayout(info_layout)
        layout.addWidget(btn_add)
        
        return widget

class AllOrdersPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ВСЕ ЗАКАЗЫ КЛИЕНТОВ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)
        
        self.load_orders()

    def load_orders(self):
        try:
            orders = get_all_orders()
            
            self.table.setRowCount(len(orders))
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels(["ID заказа", "Клиент", "Автомобиль", "Цена", "Дата", "Менеджер"])
            
            for row, order in enumerate(orders):
                self.table.setItem(row, 0, QTableWidgetItem(str(order['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(f"{order['client_name']}"))
                self.table.setItem(row, 2, QTableWidgetItem(f"{order['brand']} {order['model']}"))
                self.table.setItem(row, 3, QTableWidgetItem(f"{order['final_price']:,.0f} ₽"))
                self.table.setItem(row, 4, QTableWidgetItem(str(order['sale_date'])))
                self.table.setItem(row, 5, QTableWidgetItem(f"{order['employee_name']}"))
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить заказы: {str(e)}")

class CarCatalogPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("КАТАЛОГ АВТОМОБИЛЕЙ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background-color: {COLORS['secondary_bg']};
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS['accent_green']};
                min-height: 20px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {COLORS['accent_teal']};
            }}
        """)

        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setAlignment(Qt.AlignTop)
        self.cards_layout.setHorizontalSpacing(15)
        self.cards_layout.setVerticalSpacing(15)
        self.cards_layout.setContentsMargins(10, 10, 10, 10)

        scroll_area.setWidget(self.cards_container)

        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)

        layout.addWidget(title)
        layout.addWidget(scroll_area)
        layout.addWidget(btn_back)

        self.load_cars()

    def load_cars(self):
        try:
            for i in reversed(range(self.cards_layout.count())): 
                widget = self.cards_layout.itemAt(i).widget()
                if widget:
                    widget.setParent(None)
            
            cars = get_available_cars()
            
            if not cars:
                no_cars_label = QLabel("В НАСТОЯЩЕЕ ВРЕМЯ НЕТ ДОСТУПНЫХ АВТОМОБИЛЕЙ")
                no_cars_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 16px; font-family: 'Segoe UI';")
                no_cars_label.setAlignment(Qt.AlignCenter)
                self.cards_layout.addWidget(no_cars_label, 0, 0, 1, 3)
                return
            
            for i, car in enumerate(cars):
                row = i // 3
                col = i % 3
                try:
                    car_card = CarCard(car, self.user, self.load_cars)
                    self.cards_layout.addWidget(car_card, row, col)
                except Exception as e:
                    continue
                    
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить автомобили: {str(e)}")

class AllCarsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("ВЕСЬ АССОРТИМЕНТ АВТОМОБИЛЕЙ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)

        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)

        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)

        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)

        self.load_cars()

    def load_cars(self):
        try:
            cars = get_all_cars()
            
            self.table.setRowCount(len(cars))
            self.table.setColumnCount(7)
            self.table.setHorizontalHeaderLabels(["ID", "Марка", "Модель", "Год", "Цвет", "Цена", "Статус"])
            
            for row, car in enumerate(cars):
                self.table.setItem(row, 0, QTableWidgetItem(str(car['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(car['brand']))
                self.table.setItem(row, 2, QTableWidgetItem(car['model']))
                self.table.setItem(row, 3, QTableWidgetItem(str(car['year'])))
                self.table.setItem(row, 4, QTableWidgetItem(car['color']))
                self.table.setItem(row, 5, QTableWidgetItem(f"{car['price']:,.0f} ₽"))
                
                status_item = QTableWidgetItem(car['status'])
                if car['status'] == 'в наличии':
                    status_item.setForeground(QColor(COLORS['success']))
                else:
                    status_item.setForeground(QColor(COLORS['danger']))
                self.table.setItem(row, 6, status_item)
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить автомобили: {str(e)}")

class RealtimeStatsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def get_realtime_stats(self):
        """Получение статистики в реальном времени"""
        try:
            conn = get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM CARS")
            total_cars = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM CARS WHERE status = 'в наличии'")
            available_cars = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM CARS WHERE status = 'продан'")
            sold_cars = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM ORDERS")
            total_orders = cursor.fetchone()[0]
            cursor.execute("SELECT SUM(final_price) FROM ORDERS")
            total_revenue = cursor.fetchone()[0] or 0
            cursor.execute("SELECT COUNT(*) FROM CLIENTS")
            total_clients = cursor.fetchone()[0]
            conn.close()
            stats = [
                ("Всего автомобилей", total_cars, COLORS['accent_green']),
                ("В наличии", available_cars, COLORS['success']),
                ("Продано", sold_cars, COLORS['accent_teal']),
                ("Всего заказов", total_orders, COLORS['accent_green']),
                ("Общая выручка", f"{total_revenue:,.0f} ₽", COLORS['success']),
                ("Всего клиентов", total_clients, COLORS['accent_teal'])
            ]
            return stats
        except Exception as e:
            raise Exception(f"Не удалось загрузить статистику: {str(e)}")

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("СТАТИСТИКА В РЕАЛЬНОМ ВРЕМЕНИ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        try:
            stats_container = QWidget()
            stats_container.setStyleSheet(f"""
                background-color: {COLORS['secondary_bg']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                padding: 25px;
            """)
            stats_layout = QGridLayout(stats_container)
            stats_layout.setSpacing(15)
            stats = self.get_realtime_stats()
            stats_widgets = []
            for i, (label, value, color) in enumerate(stats):
                stat_widget = QWidget()
                stat_widget.setStyleSheet(f"""
                    background-color: {COLORS['primary_bg']};
                    border: 2px solid {color};
                    border-radius: 8px;
                    padding: 15px;
                """)
                stat_layout = QVBoxLayout(stat_widget)
                value_label = QLabel(str(value))
                value_label.setStyleSheet(f"""
                    color: {color};
                    font-size: 24px;
                    font-weight: bold;
                    font-family: 'Segoe UI';
                """)
                value_label.setAlignment(Qt.AlignCenter)
                name_label = QLabel(label)
                name_label.setStyleSheet(f"""
                    color: {COLORS['text_secondary']};
                    font-size: 14px;
                    font-family: 'Segoe UI';
                """)
                name_label.setAlignment(Qt.AlignCenter)
                stat_layout.addWidget(value_label)
                stat_layout.addWidget(name_label)
                stats_widgets.append(stat_widget)
            for i, widget in enumerate(stats_widgets):
                row = i // 3
                col = i % 3
                stats_layout.addWidget(widget, row, col)
            layout.addWidget(title)
            layout.addWidget(stats_container)
        except Exception as e:
            error_label = QLabel(f"❌ Не удалось загрузить статистику:\n{str(e)}")
            error_label.setStyleSheet(f"color: {COLORS['danger']}; font-size: 16px; font-family: 'Segoe UI';")
            error_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(title)
            layout.addWidget(error_label)
        
        btn_refresh = QPushButton("🔄 ОБНОВИТЬ СТАТИСТИКУ")
        btn_refresh.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin: 15px 0;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_refresh.clicked.connect(self.refresh_stats)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 10px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(btn_refresh)
        layout.addWidget(btn_back)
        layout.addStretch()

    def refresh_stats(self):
        self.parent().parent().show_realtime_stats_page()

class OrdersPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("МОИ ЗАКАЗЫ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)
        
        self.load_orders()

    def load_orders(self):
        try:
            client_id = get_or_create_client_for_user(self.user['id'], self.user['username'])
            orders = get_client_orders(client_id)
            
            self.table.setRowCount(len(orders))
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels(["ID заказа", "Марка", "Модель", "VIN", "Цена", "Дата заказа"])
            
            for row, order in enumerate(orders):
                self.table.setItem(row, 0, QTableWidgetItem(str(order['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(order['brand']))
                self.table.setItem(row, 2, QTableWidgetItem(order['model']))
                self.table.setItem(row, 3, QTableWidgetItem(order['vin']))
                self.table.setItem(row, 4, QTableWidgetItem(f"{order['final_price']:,.0f} ₽"))
                self.table.setItem(row, 5, QTableWidgetItem(str(order['sale_date'])))
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить заказы: {str(e)}")

class ReviewsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ОСТАВИТЬ ОТЗЫВ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        orders_info = QLabel("Вы можете оставить отзыв только на свои завершенные заказы")
        orders_info.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 14px; font-family: 'Segoe UI'; margin-bottom: 10px;")
        orders_info.setAlignment(Qt.AlignCenter)
        
        form_container = QWidget()
        form_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 12px;
            padding: 25px;
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(15)
        
        self.order_id_edit = QLineEdit()
        self.order_id_edit.setPlaceholderText("Введите ID вашего заказа")
        self.rating_spin = QSpinBox()
        self.rating_spin.setRange(1, 5)
        self.rating_spin.setValue(5)
        self.comment_edit = QTextEdit()
        self.comment_edit.setPlaceholderText("Напишите ваш отзыв...")
        self.comment_edit.setMaximumHeight(100)
        
        input_style = f"""
            QLineEdit, QSpinBox, QTextEdit {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                padding: 10px;
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus, QSpinBox:focus, QTextEdit:focus {{
                border-color: {COLORS['accent_green']};
                background-color: {COLORS['secondary_bg']};
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background-color: {COLORS['accent_green']};
                border: none;
                border-radius: 3px;
            }}
        """
        
        self.order_id_edit.setStyleSheet(input_style)
        self.rating_spin.setStyleSheet(input_style)
        self.comment_edit.setStyleSheet(input_style)
        
        form_layout.addRow("ID заказа:", self.order_id_edit)
        form_layout.addRow("Оценка (1-5):", self.rating_spin)
        form_layout.addRow("Комментарий:", self.comment_edit)
        
        for i in range(form_layout.rowCount()):
            label = form_layout.itemAt(i, QFormLayout.LabelRole).widget()
            if label:
                label.setStyleSheet(f"color: {COLORS['accent_green']}; font-size: 14px; font-family: 'Segoe UI'; font-weight: bold;")
        
        btn_submit = QPushButton("📝 ОТПРАВИТЬ ОТЗЫВ")
        btn_submit.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 15px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_submit.clicked.connect(self.submit_review)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['accent_green']};
                border: 2px solid {COLORS['accent_green']};
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 10px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(orders_info)
        layout.addWidget(form_container)
        layout.addWidget(btn_submit)
        layout.addWidget(btn_back)
        layout.addStretch()

    def submit_review(self):
        try:
            order_id = int(self.order_id_edit.text())
            rating = self.rating_spin.value()
            comment = self.comment_edit.toPlainText().strip()
            
            if not order_id or not comment:
                QMessageBox.warning(self, "ВНИМАНИЕ", "Заполните все поля.")
                return
            
            client_id = get_or_create_client_for_user(self.user['id'], self.user['username'])
            
            add_review(client_id, order_id, rating, comment)
            QMessageBox.information(self, "✅ УСПЕХ", "Отзыв успешно добавлен!")
            
            self.order_id_edit.clear()
            self.rating_spin.setValue(5)
            self.comment_edit.clear()
            
        except ValueError:
            QMessageBox.warning(self, "❌ ОШИБКА", "Введите корректный ID заказа.")
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось добавить отзыв: {str(e)}")

class MyReviewsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ОТЗЫВЫ КЛИЕНТОВ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)
        
        self.load_reviews()

    def load_reviews(self):
        try:
            reviews = get_client_reviews()  
            
            self.table.setRowCount(len(reviews))
            self.table.setColumnCount(4)  
            self.table.setHorizontalHeaderLabels(["Клиент", "Оценка", "Отзыв", "Дата"])
            
            for row, review in enumerate(reviews):
                client_name = review.get('client_name', 'Неизвестный клиент')
                self.table.setItem(row, 0, QTableWidgetItem(client_name))
                
                rating_stars = "★" * review['rating'] + "☆" * (5 - review['rating'])
                rating_item = QTableWidgetItem(rating_stars)
                rating_item.setForeground(QColor(COLORS['accent_green']))
                self.table.setItem(row, 1, rating_item)
                
                comment = review['comment'] if review['comment'] else "Без комментария"
                self.table.setItem(row, 2, QTableWidgetItem(comment))
                
                self.table.setItem(row, 3, QTableWidgetItem(str(review['review_date'])))
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.table.resizeColumnToContents(0)  
            self.table.resizeColumnToContents(1)  
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить отзывы: {str(e)}")

class RegisterPage(QWidget):
    def __init__(self, go_login):
        super().__init__()
        self.go_login = go_login
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("РЕГИСТРАЦИЯ")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 36px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        form_container = QWidget()
        form_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 15px;
            padding: 40px;
            max-width: 500px;
            margin: 0 auto;
        """)
        form_layout = QVBoxLayout(form_container)
        form_layout.setSpacing(15)
        
        self.first_name_input = QLineEdit()
        self.first_name_input.setPlaceholderText("Введите ваше имя")
        self.last_name_input = QLineEdit()
        self.last_name_input.setPlaceholderText("Введите вашу фамилию")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Придумайте логин")
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Введите ваш email")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Придумайте пароль")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Повторите пароль")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        
        input_style = f"""
            QLineEdit {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                padding: 12px;
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus {{
                border-color: {COLORS['accent_green']};
            }}
        """
        
        for input_field in [self.first_name_input, self.last_name_input, self.username_input, 
                           self.email_input, self.password_input, self.confirm_password_input]:
            input_field.setStyleSheet(input_style)
        
        
        form_layout.addWidget(QLabel("Имя:"))
        form_layout.addWidget(self.first_name_input)
        form_layout.addWidget(QLabel("Фамилия:"))
        form_layout.addWidget(self.last_name_input)
        form_layout.addWidget(QLabel("Логин:"))
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(QLabel("Email:"))
        form_layout.addWidget(self.email_input)
        form_layout.addWidget(QLabel("Пароль:"))
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(QLabel("Подтверждение пароля:"))
        form_layout.addWidget(self.confirm_password_input)
        
        
        for i in range(form_layout.count()):
            widget = form_layout.itemAt(i).widget()
            if isinstance(widget, QLabel):
                widget.setStyleSheet(f"color: {COLORS['accent_green']}; font-size: 14px; font-weight: bold; font-family: 'Segoe UI'; margin-top: 10px;")
        
        btn_register = QPushButton("✅ ЗАРЕГИСТРИРОВАТЬСЯ")
        btn_register.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 15px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_register.clicked.connect(self.register)
        
        btn_back = QPushButton("◀ НАЗАД К ВХОДУ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['accent_green']};
                border: 2px solid {COLORS['accent_green']};
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 10px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
        """)
        btn_back.clicked.connect(self.go_login)
        
        layout.addWidget(title)
        layout.addWidget(form_container)
        layout.addWidget(btn_register)
        layout.addWidget(btn_back)
        layout.addStretch()

    def register(self):
        first_name = self.first_name_input.text().strip()
        last_name = self.last_name_input.text().strip()
        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        
        if not all([first_name, last_name, username, email, password, confirm_password]):
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        if password != confirm_password:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return
        if len(password) < 3:
            QMessageBox.warning(self, "Ошибка", "Пароль должен содержать минимум 3 символа")
            return
        try:
            create_user(username, email, password, first_name, last_name)
            QMessageBox.information(self, "Успех", "Регистрация прошла успешно! Теперь вы можете войти.")
            self.go_login()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

class ClientMainMenuPage(QWidget):
    def __init__(self, user, logout_callback):
        super().__init__()
        self.user = user
        self.logout_callback = logout_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 20, 40, 20)
        
        title = QLabel("AUTO DREAMS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 42px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        subtitle = QLabel("ПРЕМИАЛЬНЫЕ АВТОМОБИЛИ")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            font-size: 20px;
            color: {COLORS['accent_teal']};
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        
        welcome_text = f"ДОБРО ПОЖАЛОВАТЬ, {self.user['first_name']} {self.user['last_name']}!"
        welcome = QLabel(welcome_text)
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setStyleSheet(f"""
            font-size: 18px;
            color: {COLORS['text_secondary']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        menu_container = QWidget()
        menu_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 15px;
            padding: 30px;
        """)
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setAlignment(Qt.AlignCenter)
        menu_layout.setSpacing(15)
        
        menu_label = QLabel("ГЛАВНОЕ МЕНЮ")
        menu_label.setAlignment(Qt.AlignCenter)
        menu_label.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        btn_assortment = self.create_menu_button("📦 АССОРТИМЕНТ АВТОМОБИЛЕЙ")
        btn_orders = self.create_menu_button("📋 МОИ ЗАКАЗЫ")
        btn_reviews = self.create_menu_button("⭐ ОСТАВИТЬ ОТЗЫВ")
        btn_my_reviews = self.create_menu_button("📝 ОТЗЫВЫ КЛИЕНТОВ")
        btn_exit = self.create_menu_button("🚪 ВЫХОД")
        
        btn_assortment.clicked.connect(self.show_assortment)
        btn_orders.clicked.connect(self.show_orders)
        btn_reviews.clicked.connect(self.show_reviews)
        btn_my_reviews.clicked.connect(self.show_my_reviews)
        btn_exit.clicked.connect(self.logout_callback)
        
        menu_layout.addWidget(btn_assortment)
        menu_layout.addWidget(btn_orders)
        menu_layout.addWidget(btn_reviews)
        menu_layout.addWidget(btn_my_reviews)
        menu_layout.addWidget(btn_exit)
        
        instruction_frame = QFrame()
        instruction_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['secondary_bg']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                margin-top: 30px;
                padding: 20px;
            }}
        """)
        
        instruction_layout = QVBoxLayout(instruction_frame)
        
        instruction_title = QLabel("ИНСТРУКЦИЯ")
        instruction_title.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        instruction_text = QLabel(
            "• АССОРТИМЕНТ - просмотр и покупка автомобилей\n"
            "• МОИ ЗАКАЗЫ - история ваших покупок\n"  
            "• ОСТАВИТЬ ОТЗЫВ - написать отзыв о покупке\n"
            "• ОТЗЫВЫ КЛИЕНТОВ - просмотр отзывов всех клиентов\n"
            "• ВЫХОД - возврат к окну авторизации"
        )
        instruction_text.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; line-height: 1.5; font-family: 'Segoe UI';")
        
        instruction_layout.addWidget(instruction_title)
        instruction_layout.addWidget(instruction_text)
        
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addWidget(welcome)
        main_layout.addWidget(Line())
        main_layout.addWidget(menu_label)
        main_layout.addWidget(menu_container, 1)
        main_layout.addWidget(instruction_frame)
        main_layout.addStretch()

    def create_menu_button(self, text):
        button = QPushButton(text)
        button.setMinimumSize(350, 60)  
        button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 20px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                margin: 5px 0;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        return button

    def show_assortment(self):
        self.parent().parent().show_car_catalog()
    
    def show_orders(self):
        self.parent().parent().show_orders_page()
    
    def show_reviews(self):
        self.parent().parent().show_reviews_page()
    
    def show_my_reviews(self):
        self.parent().parent().show_my_reviews_page()

class EmployeeMainMenuPage(QWidget):
    def __init__(self, user, logout_callback):
        super().__init__()
        self.user = user
        self.logout_callback = logout_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 20, 40, 20)
        
        title = QLabel("AUTO DREAMS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 42px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        subtitle = QLabel("ПАНЕЛЬ СОТРУДНИКА")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            font-size: 20px;
            color: {COLORS['accent_teal']};
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        
        welcome_text = f"ДОБРО ПОЖАЛОВАТЬ, {self.user['first_name']} {self.user['last_name']}!"
        welcome = QLabel(welcome_text)
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setStyleSheet(f"""
            font-size: 18px;
            color: {COLORS['text_secondary']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        menu_container = QWidget()
        menu_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 15px;
            padding: 30px;
        """)
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setAlignment(Qt.AlignCenter)
        menu_layout.setSpacing(15)
        
        menu_label = QLabel("ПАНЕЛЬ УПРАВЛЕНИЯ")
        menu_label.setAlignment(Qt.AlignCenter)
        menu_label.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 30px;
            font-family: 'Segoe UI';
        """)
        
        btn_manage_stock = self.create_menu_button("📦 УПРАВЛЕНИЕ ЗАПАСАМИ")
        btn_view_orders = self.create_menu_button("📋 ВСЕ ЗАКАЗЫ")
        btn_realtime_stats = self.create_menu_button("📊 СТАТИСТИКА")
        btn_exit = self.create_menu_button("🚪 ВЫХОД")
        
        btn_manage_stock.clicked.connect(self.show_manage_stock)
        btn_view_orders.clicked.connect(self.show_all_orders)
        btn_realtime_stats.clicked.connect(self.show_realtime_stats)
        btn_exit.clicked.connect(self.logout_callback)
        
        menu_layout.addWidget(btn_manage_stock)
        menu_layout.addWidget(btn_view_orders)
        menu_layout.addWidget(btn_realtime_stats)
        menu_layout.addWidget(btn_exit)
        
        instruction_frame = QFrame()
        instruction_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['secondary_bg']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                margin-top: 30px;
                padding: 20px;
            }}
        """)
        
        instruction_layout = QVBoxLayout(instruction_frame)
        
        instruction_title = QLabel("ИНСТРУКЦИЯ СОТРУДНИКА")
        instruction_title.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['accent_green']};
            margin-bottom: 10px;
            font-family: 'Segoe UI';
        """)
        
        instruction_text = QLabel(
            "• УПРАВЛЕНИЕ ЗАПАСАМИ - добавление автомобилей в наличии\n"
            "• ВСЕ ЗАКАЗЫ - просмотр всех заказов клиентов\n"  
            "• СТАТИСТИКА - актуальные данные о продажах\n"
            "• ВЫХОД - возврат к окну авторизации"
        )
        instruction_text.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; line-height: 1.5; font-family: 'Segoe UI';")
        
        instruction_layout.addWidget(instruction_title)
        instruction_layout.addWidget(instruction_text)
        
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addWidget(welcome)
        main_layout.addWidget(Line())
        main_layout.addWidget(menu_label)
        main_layout.addWidget(menu_container, 1)
        main_layout.addWidget(instruction_frame)
        main_layout.addStretch()

    def create_menu_button(self, text):
        button = QPushButton(text)
        button.setMinimumSize(350, 60)  
        button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 20px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                margin: 5px 0;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        return button

    def show_manage_stock(self):
        self.parent().parent().show_manage_stock_page()
    
    def show_all_orders(self):
        self.parent().parent().show_all_orders_page()
    
    def show_realtime_stats(self):
        self.parent().parent().show_realtime_stats_page()

class ManageStockPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("УПРАВЛЕНИЕ ЗАПАСАМИ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        available_cars = [
            {"brand": "Audi", "model": "A5", "year": 2023, "price": 4200000},
            {"brand": "BMW", "model": "M5", "year": 2023, "price": 8500000},
            {"brand": "Hyundai", "model": "Creta", "year": 2023, "price": 1800000},
            {"brand": "Kia", "model": "Rio", "year": 2023, "price": 1200000},
            {"brand": "Lada", "model": "Niva", "year": 2023, "price": 800000},
            {"brand": "Mercedes", "model": "Benz CLS 63 AMG", "year": 2023, "price": 9500000},
            {"brand": "Nissan", "model": "Qashqai", "year": 2023, "price": 2200000},
            {"brand": "Skoda", "model": "Octavia", "year": 2023, "price": 1600000},
            {"brand": "Toyota", "model": "Land Cruiser", "year": 2023, "price": 6500000},
            {"brand": "Volkswagen", "model": "Tiguan", "year": 2023, "price": 2400000}
        ]
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
        """)
        
        container = QWidget()
        container_layout = QVBoxLayout(container)
        
        for car in available_cars:
            car_widget = self.create_car_stock_widget(car)
            container_layout.addWidget(car_widget)
        
        container_layout.addStretch()
        scroll_area.setWidget(container)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(scroll_area)
        layout.addWidget(btn_back)

    def create_car_stock_widget(self, car):
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['secondary_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                margin: 5px;
                padding: 15px;
            }}
        """)
        
        layout = QHBoxLayout(widget)
        
        info_layout = QVBoxLayout()
        title_label = QLabel(f"{car['brand']} {car['model']} {car['year']}")
        title_label.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 16px; font-weight: bold;")
        
        price_label = QLabel(f"{car['price']:,.0f} ₽")
        price_label.setStyleSheet(f"color: {COLORS['accent_green']}; font-size: 14px;")
        
        image_layout = QHBoxLayout()
        image_label = QLabel("Файл изображения:")
        image_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        
        image_input = QLineEdit()
        image_input.setPlaceholderText(f"{car['brand']}_{car['model']}.jpg")
        image_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
                padding: 5px;
                font-size: 12px;
            }}
        """)
        
        image_layout.addWidget(image_label)
        image_layout.addWidget(image_input)
        
        info_layout.addWidget(title_label)
        info_layout.addWidget(price_label)
        info_layout.addLayout(image_layout)
        
        quantity_layout = QHBoxLayout()
        quantity_label = QLabel("Количество:")
        quantity_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        
        quantity_spin = QSpinBox()
        quantity_spin.setRange(1, 100)
        quantity_spin.setValue(1)
        quantity_spin.setStyleSheet(f"""
            QSpinBox {{
                background-color: {COLORS['primary_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
                padding: 5px;
            }}
        """)
        
        quantity_layout.addWidget(quantity_label)
        quantity_layout.addWidget(quantity_spin)
        quantity_layout.addStretch()
        
        info_layout.addLayout(quantity_layout)
        
        btn_add = QPushButton("➕ ДОБАВИТЬ")
        btn_add.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 8px 15px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        
        def add_car_stock():
            quantity = quantity_spin.value()
            image_filename = image_input.text().strip() or f"{car['brand']}_{car['model']}.jpg"
            
            images_path = os.path.join(os.path.dirname(__file__), "images")
            image_path = os.path.join(images_path, image_filename)
            
            if not os.path.exists(image_path):
                QMessageBox.warning(self, "⚠️ ВНИМАНИЕ", 
                                f"Файл '{image_filename}' не найден в папке images!\n"
                                f"Автомобиль будет добавлен без изображения.")
            
            try:
                added_count = add_car_quantity(car['brand'], car['model'], quantity)
                
                if added_count > 0:
                    QMessageBox.information(self, "✅ УСПЕХ", 
                                        f"Добавлено {added_count} автомобилей {car['brand']} {car['model']}!")
                else:
                    QMessageBox.warning(self, "⚠️ ВНИМАНИЕ", 
                                    "Не удалось добавить автомобили (возможно, проблемы с уникальными VIN)")
                
                quantity_spin.setValue(1)
                image_input.clear()
                
            except Exception as e:
                QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось добавить автомобили: {str(e)}")
        
        btn_add.clicked.connect(add_car_stock)
        
        layout.addLayout(info_layout)
        layout.addWidget(btn_add)
        
        return widget

class AllOrdersPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ВСЕ ЗАКАЗЫ КЛИЕНТОВ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)
        
        self.load_orders()

    def load_orders(self):
        try:
            orders = get_all_orders()
            
            self.table.setRowCount(len(orders))
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels(["ID заказа", "Клиент", "Автомобиль", "Цена", "Дата", "Менеджер"])
            
            for row, order in enumerate(orders):
                self.table.setItem(row, 0, QTableWidgetItem(str(order['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(f"{order['client_name']}"))
                self.table.setItem(row, 2, QTableWidgetItem(f"{order['brand']} {order['model']}"))
                self.table.setItem(row, 3, QTableWidgetItem(f"{order['final_price']:,.0f} ₽"))
                self.table.setItem(row, 4, QTableWidgetItem(str(order['sale_date'])))
                self.table.setItem(row, 5, QTableWidgetItem(f"{order['employee_name']}"))
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить заказы: {str(e)}")

class CarCatalogPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("КАТАЛОГ АВТОМОБИЛЕЙ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background-color: {COLORS['secondary_bg']};
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS['accent_green']};
                min-height: 20px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {COLORS['accent_teal']};
            }}
        """)

        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setAlignment(Qt.AlignTop)
        self.cards_layout.setHorizontalSpacing(15)
        self.cards_layout.setVerticalSpacing(15)
        self.cards_layout.setContentsMargins(10, 10, 10, 10)

        scroll_area.setWidget(self.cards_container)

        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)

        layout.addWidget(title)
        layout.addWidget(scroll_area)
        layout.addWidget(btn_back)

        self.load_cars()

    def load_cars(self):
        try:
            for i in reversed(range(self.cards_layout.count())): 
                widget = self.cards_layout.itemAt(i).widget()
                if widget:
                    widget.setParent(None)
            
            cars = get_available_cars()
            
            if not cars:
                no_cars_label = QLabel("В НАСТОЯЩЕЕ ВРЕМЯ НЕТ ДОСТУПНЫХ АВТОМОБИЛЕЙ")
                no_cars_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 16px; font-family: 'Segoe UI';")
                no_cars_label.setAlignment(Qt.AlignCenter)
                self.cards_layout.addWidget(no_cars_label, 0, 0, 1, 3)
                return
            
            for i, car in enumerate(cars):
                row = i // 3
                col = i % 3
                try:
                    car_card = CarCard(car, self.user, self.load_cars)
                    self.cards_layout.addWidget(car_card, row, col)
                except Exception as e:
                    continue
                    
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить автомобили: {str(e)}")

class AllCarsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("ВЕСЬ АССОРТИМЕНТ АВТОМОБИЛЕЙ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)

        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)

        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)

        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)

        self.load_cars()

    def load_cars(self):
        try:
            cars = get_all_cars()
            
            self.table.setRowCount(len(cars))
            self.table.setColumnCount(7)
            self.table.setHorizontalHeaderLabels(["ID", "Марка", "Модель", "Год", "Цвет", "Цена", "Статус"])
            
            for row, car in enumerate(cars):
                self.table.setItem(row, 0, QTableWidgetItem(str(car['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(car['brand']))
                self.table.setItem(row, 2, QTableWidgetItem(car['model']))
                self.table.setItem(row, 3, QTableWidgetItem(str(car['year'])))
                self.table.setItem(row, 4, QTableWidgetItem(car['color']))
                self.table.setItem(row, 5, QTableWidgetItem(f"{car['price']:,.0f} ₽"))
                
                status_item = QTableWidgetItem(car['status'])
                if car['status'] == 'в наличии':
                    status_item.setForeground(QColor(COLORS['success']))
                else:
                    status_item.setForeground(QColor(COLORS['danger']))
                self.table.setItem(row, 6, status_item)
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить автомобили: {str(e)}")

class RealtimeStatsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def get_realtime_stats(self):
        """Получение статистики в реальном времени"""
        try:
            conn = get_conn()
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM cars")
            total_cars = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM cars WHERE status = 'в наличии'")
            available_cars = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM cars WHERE status = 'продан'")
            sold_cars = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM orders")
            total_orders = cursor.fetchone()[0]
            
            cursor.execute("SELECT SUM(final_price) FROM orders")
            total_revenue = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT COUNT(*) FROM clients")
            total_clients = cursor.fetchone()[0]
            
            conn.close()
            
            stats = [
                ("Всего автомобилей", total_cars, COLORS['accent_green']),
                ("В наличии", available_cars, COLORS['success']),
                ("Продано", sold_cars, COLORS['accent_teal']),
                ("Всего заказов", total_orders, COLORS['accent_green']),
                ("Общая выручка", f"{total_revenue:,.0f} ₽", COLORS['success']),
                ("Всего клиентов", total_clients, COLORS['accent_teal'])
            ]
            return stats
        except Exception as e:
            raise Exception(f"Не удалось загрузить статистику: {str(e)}")

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("СТАТИСТИКА В РЕАЛЬНОМ ВРЕМЕНИ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        try:
            stats_container = QWidget()
            stats_container.setStyleSheet(f"""
                background-color: {COLORS['secondary_bg']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                padding: 25px;
            """)
            stats_layout = QGridLayout(stats_container)
            stats_layout.setSpacing(15)
            stats = self.get_realtime_stats()
            stats_widgets = []
            for i, (label, value, color) in enumerate(stats):
                stat_widget = QWidget()
                stat_widget.setStyleSheet(f"""
                    background-color: {COLORS['primary_bg']};
                    border: 2px solid {color};
                    border-radius: 8px;
                    padding: 15px;
                """)
                stat_layout = QVBoxLayout(stat_widget)
                value_label = QLabel(str(value))
                value_label.setStyleSheet(f"""
                    color: {color};
                    font-size: 24px;
                    font-weight: bold;
                    font-family: 'Segoe UI';
                """)
                value_label.setAlignment(Qt.AlignCenter)
                name_label = QLabel(label)
                name_label.setStyleSheet(f"""
                    color: {COLORS['text_secondary']};
                    font-size: 14px;
                    font-family: 'Segoe UI';
                """)
                name_label.setAlignment(Qt.AlignCenter)
                stat_layout.addWidget(value_label)
                stat_layout.addWidget(name_label)
                stats_widgets.append(stat_widget)
            for i, widget in enumerate(stats_widgets):
                row = i // 3
                col = i % 3
                stats_layout.addWidget(widget, row, col)
            layout.addWidget(title)
            layout.addWidget(stats_container)
        except Exception as e:
            error_label = QLabel(f"❌ Не удалось загрузить статистику:\n{str(e)}")
            error_label.setStyleSheet(f"color: {COLORS['danger']}; font-size: 16px; font-family: 'Segoe UI';")
            error_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(title)
            layout.addWidget(error_label)
        
        btn_refresh = QPushButton("🔄 ОБНОВИТЬ СТАТИСТИКУ")
        btn_refresh.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin: 15px 0;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_refresh.clicked.connect(self.refresh_stats)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 10px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(btn_refresh)
        layout.addWidget(btn_back)
        layout.addStretch()

    def refresh_stats(self):
        self.parent().parent().show_realtime_stats_page()

class OrdersPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("МОИ ЗАКАЗЫ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)
        
        self.load_orders()

    def load_orders(self):
        try:
            client_id = get_or_create_client_for_user(self.user['id'], self.user['username'])
            orders = get_client_orders(client_id)
            
            self.table.setRowCount(len(orders))
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels(["ID заказа", "Марка", "Модель", "VIN", "Цена", "Дата заказа"])
            
            for row, order in enumerate(orders):
                self.table.setItem(row, 0, QTableWidgetItem(str(order['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(order['brand']))
                self.table.setItem(row, 2, QTableWidgetItem(order['model']))
                self.table.setItem(row, 3, QTableWidgetItem(order['vin']))
                self.table.setItem(row, 4, QTableWidgetItem(f"{order['final_price']:,.0f} ₽"))
                self.table.setItem(row, 5, QTableWidgetItem(str(order['sale_date'])))
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить заказы: {str(e)}")

class ReviewsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ОСТАВИТЬ ОТЗЫВ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        orders_info = QLabel("Вы можете оставить отзыв только на свои завершенные заказы")
        orders_info.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 14px; font-family: 'Segoe UI'; margin-bottom: 10px;")
        orders_info.setAlignment(Qt.AlignCenter)
        
        form_container = QWidget()
        form_container.setStyleSheet(f"""
            background-color: {COLORS['secondary_bg']};
            border: 2px solid {COLORS['accent_green']};
            border-radius: 12px;
            padding: 25px;
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(15)
        
        self.order_id_edit = QLineEdit()
        self.order_id_edit.setPlaceholderText("Введите ID вашего заказа")
        self.rating_spin = QSpinBox()
        self.rating_spin.setRange(1, 5)
        self.rating_spin.setValue(5)
        self.comment_edit = QTextEdit()
        self.comment_edit.setPlaceholderText("Напишите ваш отзыв...")
        self.comment_edit.setMaximumHeight(100)
        
        input_style = f"""
            QLineEdit, QSpinBox, QTextEdit {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                padding: 10px;
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus, QSpinBox:focus, QTextEdit:focus {{
                border-color: {COLORS['accent_green']};
                background-color: {COLORS['secondary_bg']};
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background-color: {COLORS['accent_green']};
                border: none;
                border-radius: 3px;
            }}
        """
        
        self.order_id_edit.setStyleSheet(input_style)
        self.rating_spin.setStyleSheet(input_style)
        self.comment_edit.setStyleSheet(input_style)
        
        form_layout.addRow("ID заказа:", self.order_id_edit)
        form_layout.addRow("Оценка (1-5):", self.rating_spin)
        form_layout.addRow("Комментарий:", self.comment_edit)
        
        for i in range(form_layout.rowCount()):
            label = form_layout.itemAt(i, QFormLayout.LabelRole).widget()
            if label:
                label.setStyleSheet(f"color: {COLORS['accent_green']}; font-size: 14px; font-family: 'Segoe UI'; font-weight: bold;")
        
        btn_submit = QPushButton("📝 ОТПРАВИТЬ ОТЗЫВ")
        btn_submit.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 15px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_submit.clicked.connect(self.submit_review)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['accent_green']};
                border: 2px solid {COLORS['accent_green']};
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 10px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(orders_info)
        layout.addWidget(form_container)
        layout.addWidget(btn_submit)
        layout.addWidget(btn_back)
        layout.addStretch()

    def submit_review(self):
        try:
            order_id = int(self.order_id_edit.text())
            rating = self.rating_spin.value()
            comment = self.comment_edit.toPlainText().strip()
            
            if not order_id or not comment:
                QMessageBox.warning(self, "ВНИМАНИЕ", "Заполните все поля.")
                return
            
            client_id = get_or_create_client_for_user(self.user['id'], self.user['username'])
            
            add_review(client_id, order_id, rating, comment)
            QMessageBox.information(self, "✅ УСПЕХ", "Отзыв успешно добавлен!")
            
            self.order_id_edit.clear()
            self.rating_spin.setValue(5)
            self.comment_edit.clear()
            
        except ValueError:
            QMessageBox.warning(self, "❌ ОШИБКА", "Введите корректный ID заказа.")
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось добавить отзыв: {str(e)}")

class MyReviewsPage(QWidget):
    def __init__(self, user, back_callback):
        super().__init__()
        self.user = user
        self.back_callback = back_callback
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {COLORS['primary_bg']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("ОТЗЫВЫ КЛИЕНТОВ")
        title.setStyleSheet(f"""
            font-size: 28px; 
            color: {COLORS['accent_green']}; 
            font-weight: bold; 
            margin-bottom: 20px;
            font-family: 'Segoe UI';
        """)
        title.setAlignment(Qt.AlignCenter)
        
        self.table = QTableWidget()
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                gridline-color: {COLORS['border']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 8px;
                font-family: 'Segoe UI';
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {COLORS['border']};
                color: {COLORS['text_primary']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['accent_green']};
                color: {COLORS['text_primary']};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                padding: 12px;
                font-weight: bold;
                border: none;
                font-family: 'Segoe UI';
            }}
        """)
        
        btn_back = QPushButton("◀ НАЗАД В МЕНЮ")
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                margin-top: 20px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        btn_back.clicked.connect(self.back_callback)
        
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(btn_back)
        
        self.load_reviews()

    def load_reviews(self):
        try:
            reviews = get_client_reviews()  
            
            self.table.setRowCount(len(reviews))
            self.table.setColumnCount(4)  
            self.table.setHorizontalHeaderLabels(["Клиент", "Оценка", "Отзыв", "Дата"])
            
            for row, review in enumerate(reviews):
                client_name = review.get('client_name', 'Неизвестный клиент')
                self.table.setItem(row, 0, QTableWidgetItem(client_name))
                
                rating_stars = "★" * review['rating'] + "☆" * (5 - review['rating'])
                rating_item = QTableWidgetItem(rating_stars)
                rating_item.setForeground(QColor(COLORS['accent_green']))
                self.table.setItem(row, 1, rating_item)
                
                comment = review['comment'] if review['comment'] else "Без комментария"
                self.table.setItem(row, 2, QTableWidgetItem(comment))
                
                self.table.setItem(row, 3, QTableWidgetItem(str(review['review_date'])))
            
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.table.resizeColumnToContents(0)  
            self.table.resizeColumnToContents(1)  
            
        except Exception as e:
            QMessageBox.critical(self, "❌ ОШИБКА", f"Не удалось загрузить отзывы: {str(e)}")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AUTO DREAMS - ПРЕМИАЛЬНЫЕ АВТОМОБИЛИ")
        self.setMinimumSize(1200, 800)
        self.resize(1200, 800)
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {COLORS['primary_bg']};
            }}
            QMessageBox {{
                background-color: {COLORS['secondary_bg']};
                color: {COLORS['text_primary']};
                border: 2px solid {COLORS['accent_green']};
                border-radius: 12px;
                font-family: 'Segoe UI';
            }}
            QMessageBox QLabel {{
                color: {COLORS['text_primary']};
            }}
            QMessageBox QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['accent_green']}, stop:1 {COLORS['accent_teal']});
                color: {COLORS['text_primary']};
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                font-family: 'Segoe UI';
            }}
            QMessageBox QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0ea271, stop:1 #0c857a);
            }}
        """)
        
        self.stacked = QStackedWidget()
        self.setCentralWidget(self.stacked)
        
        self.login_page = LoginPage(
            on_login_success=self.handle_login_success,
            go_register=self.show_register
        )
        
        self.register_page = RegisterPage(go_login=self.show_login)
        
        self.stacked.addWidget(self.login_page)
        self.stacked.addWidget(self.register_page)
        
        self.show_login()
    
    def show_login(self):
        self.stacked.setCurrentWidget(self.login_page)
    
    def show_register(self):
        self.stacked.setCurrentWidget(self.register_page)
    
    def handle_login_success(self, user):
        self.user = user
        
        if user['role'] == 'employee' or user['role'] == 'admin':
            self.main_menu = EmployeeMainMenuPage(user, logout_callback=self.show_login)
        else:
            self.main_menu = ClientMainMenuPage(user, logout_callback=self.show_login)
            
        self.stacked.addWidget(self.main_menu)
        self.stacked.setCurrentWidget(self.main_menu)
    
    def show_car_catalog(self):
        try:
            self.car_catalog = CarCatalogPage(self.user, back_callback=self.show_main_menu)
            self.stacked.addWidget(self.car_catalog)
            self.stacked.setCurrentWidget(self.car_catalog)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть каталог: {str(e)}")
    
    def show_manage_stock_page(self):
        self.manage_stock = ManageStockPage(self.user, back_callback=self.show_main_menu)
        self.stacked.addWidget(self.manage_stock)
        self.stacked.setCurrentWidget(self.manage_stock)
    
    def show_all_orders_page(self):
        self.all_orders = AllOrdersPage(self.user, back_callback=self.show_main_menu)
        self.stacked.addWidget(self.all_orders)
        self.stacked.setCurrentWidget(self.all_orders)
    
    def show_realtime_stats_page(self):
        self.realtime_stats = RealtimeStatsPage(self.user, back_callback=self.show_main_menu)
        self.stacked.addWidget(self.realtime_stats)
        self.stacked.setCurrentWidget(self.realtime_stats)
    
    def show_orders_page(self):
        self.orders_page = OrdersPage(self.user, back_callback=self.show_main_menu)
        self.stacked.addWidget(self.orders_page)
        self.stacked.setCurrentWidget(self.orders_page)
    
    def show_reviews_page(self):
        self.reviews_page = ReviewsPage(self.user, back_callback=self.show_main_menu)
        self.stacked.addWidget(self.reviews_page)
        self.stacked.setCurrentWidget(self.reviews_page)
    
    def show_my_reviews_page(self):
        self.my_reviews_page = MyReviewsPage(self.user, back_callback=self.show_main_menu)
        self.stacked.addWidget(self.my_reviews_page)
        self.stacked.setCurrentWidget(self.my_reviews_page)
    
    def show_main_menu(self):
        self.stacked.setCurrentWidget(self.main_menu)

if __name__ == "__main__":
    try:
        
        print("Инициализация базы данных...")
        if init_db():
            print("База данных готова!")
        else:
            print("Предупреждение: проблемы с базой данных")
            
        app = QApplication(sys.argv)
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
        
    except Exception as e:
        QMessageBox.critical(None, "Ошибка запуска", f"Не удалось запустить приложение:\n{str(e)}")