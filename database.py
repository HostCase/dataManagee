import psycopg2
from config import DATABASE

class Database:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.connect()
        self.init_db()
        self.create_default_users()

    def connect(self):
        try:
            self.connection = psycopg2.connect(
                host=DATABASE["host"],
                database=DATABASE["database"],
                user=DATABASE["user"],
                password=DATABASE["password"],
                port=DATABASE["port"]
            )
            self.cursor = self.connection.cursor()
            print("Подключение к БД успешно")
        except psycopg2.Error as e:
            print(f"Ошибка подключения: {e}")

    def init_db(self):
        queries = [
            """
            CREATE TABLE IF NOT EXISTS shelves (
                id SERIAL PRIMARY KEY,
                shelf_number INTEGER UNIQUE NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS cells (
                id SERIAL PRIMARY KEY,
                shelf_id INTEGER REFERENCES shelves(id) ON DELETE CASCADE,
                cell_number INTEGER NOT NULL,
                UNIQUE(shelf_id, cell_number)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS documents (
                id SERIAL PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                theme VARCHAR(255) NOT NULL,
                inventory_number VARCHAR(100) UNIQUE NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                shelf_id INTEGER REFERENCES shelves(id),
                cell_id INTEGER REFERENCES cells(id),
                receipt_date DATE NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS subscribers (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(255) NOT NULL,
                department VARCHAR(255) NOT NULL,
                phone VARCHAR(20)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS accesses (
                id SERIAL PRIMARY KEY,
                document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
                subscriber_id INTEGER REFERENCES subscribers(id) ON DELETE CASCADE,
                access_date DATE NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                full_name VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL CHECK (role IN ('operator','admin','viewer')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT TRUE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id),
                action VARCHAR(255) NOT NULL,
                table_name VARCHAR(50),
                record_id INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        for q in queries:
            try:
                self.cursor.execute(q)
                self.connection.commit()
            except psycopg2.Error as e:
                print(f"Ошибка инициализации таблицы: {e}")
                self.connection.rollback()

    def create_default_users(self):
        default_users = [
            ("admin", "admin123", "Администратор системы", "admin"),
            ("operator", "operator123", "Оператор архива", "operator"),
            ("viewer", "viewer123", "Просмотр только", "viewer")
        ]
        try:
            for username, password, full_name, role in default_users:
                self.cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                if not self.cursor.fetchone():
                    self.cursor.execute(
                        "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, %s)",
                        (username, password, full_name, role)
                    )
            self.connection.commit()
        except Exception as e:
            print(f"Ошибка создания пользователей: {e}")
            self.connection.rollback()

    def execute_query(self, query, params=None):
        try:
            if params is None:
                self.cursor.execute(query)
            else:
                self.cursor.execute(query, params)
            self.connection.commit()
            return True
        except psycopg2.Error as e:
            print(f"Ошибка запроса: {e}")
            self.connection.rollback()
            return False

    def fetch_all(self, query, params=None):
        try:
            if params is None:
                self.cursor.execute(query)
            else:
                self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except psycopg2.Error as e:
            print(f"Ошибка при чтении: {e}")
            return []

    def fetch_one(self, query, params=None):
        try:
            if params is None:
                self.cursor.execute(query)
            else:
                self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except psycopg2.Error as e:
            print(f"Ошибка при чтении: {e}")
            return None

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

db = Database()
