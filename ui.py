import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkcalendar import DateEntry
from datetime import datetime
from database import db
from queries import ArchiveQueries
from auth import auth

class LoginWindow:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.root.title("Архив - Вход")
        self.root.geometry("400x250")
        frame = ttk.Frame(self.root, padding="20")
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        ttk.Label(frame, text="Система управления архивом", font=("Arial", 14, "bold")).pack(pady=10)
        ttk.Label(frame, text="Логин:").pack(anchor=tk.W, pady=(10, 0))
        self.username = ttk.Entry(frame, width=30)
        self.username.pack(pady=(0, 10))
        ttk.Label(frame, text="Пароль:").pack(anchor=tk.W)
        self.password = ttk.Entry(frame, width=30, show="*")
        self.password.pack(pady=(0, 20))
        ttk.Button(frame, text="Вход", command=self.try_login).pack(pady=10)
        ttk.Label(frame, text="Demo: admin/admin123, operator/operator123, viewer/viewer123", font=("Arial", 8), foreground="gray").pack(pady=10)

    def try_login(self):
        username = self.username.get()
        password = self.password.get()
        if auth.login(username, password):
            self.on_login_success()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

class ArchiveUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Система управления техническим архивом")
        self.root.geometry("1200x700")
        self.setup_menu()
        self.setup_header()
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.create_documents_tab()
        self.create_subscribers_tab()
        self.create_accesses_tab()
        if auth.can_view_reports():
            self.create_reports_tab()
            self.create_queries_tab()
        if auth.current_role == "admin":
            self.create_users_tab()
            self.create_audit_tab()

    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.logout)
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="?", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.about)

    def setup_header(self):
        header = ttk.Frame(self.root)
        header.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(header, text=f"Пользователь: {auth.get_user_name()} ({auth.get_role_display()})", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        ttk.Button(header, text="Выход", command=self.logout).pack(side=tk.RIGHT)

    def create_documents_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Документы")
        if auth.can_edit():
            btn_frame = ttk.Frame(frame)
            btn_frame.pack(fill=tk.X, padx=5, pady=5)
            ttk.Button(btn_frame, text="Добавить", command=self.add_document).pack(side=tk.LEFT, padx=2)
            ttk.Button(btn_frame, text="Удалить", command=self.delete_document).pack(side=tk.LEFT, padx=2)
        columns = ("ID", "Название", "Тема", "Инв. номер", "Кол-во", "Полка", "Ячейка", "Дата")
        self.documents_tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.documents_tree.column(col, width=120)
            self.documents_tree.heading(col, text=col)
        self.documents_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.refresh_documents()

    def create_subscribers_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Абоненты")
        if auth.can_edit():
            btn_frame = ttk.Frame(frame)
            btn_frame.pack(fill=tk.X, padx=5, pady=5)
            ttk.Button(btn_frame, text="Добавить", command=self.add_subscriber).pack(side=tk.LEFT, padx=2)
            ttk.Button(btn_frame, text="Удалить", command=self.delete_subscriber).pack(side=tk.LEFT, padx=2)
        columns = ("ID", "ФИО", "Отдел", "Телефон")
        self.subscribers_tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.subscribers_tree.column(col, width=200)
            self.subscribers_tree.heading(col, text=col)
        self.subscribers_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.refresh_subscribers()

    def create_accesses_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Обращения")
        if auth.can_edit():
            btn_frame = ttk.Frame(frame)
            btn_frame.pack(fill=tk.X, padx=5, pady=5)
            ttk.Button(btn_frame, text="Зафиксировать обращение", command=self.add_access).pack(side=tk.LEFT)
        columns = ("ID", "Документ", "Абонент", "Дата")
        self.accesses_tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.accesses_tree.column(col, width=220)
            self.accesses_tree.heading(col, text=col)
        self.accesses_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.refresh_accesses()

    def create_reports_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Отчеты")
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Отчет о работе", command=self.show_archive_report).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Справка по отделам", command=self.show_subscriber_report).pack(side=tk.LEFT, padx=2)
        self.report_text = tk.Text(frame, height=20, width=100)
        self.report_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def create_queries_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Запросы")
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Самый требуемый", command=self.query_most_requested).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Макс. кол-во", command=self.query_max_quantity).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Активный отдел", command=self.query_most_active).pack(side=tk.LEFT, padx=2)
        self.query_text = tk.Text(frame, height=20, width=100)
        self.query_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def create_users_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Пользователи (Admin)")
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Добавить пользователя", command=self.add_user).pack(side=tk.LEFT, padx=2)
        columns = ("ID", "Логин", "ФИО", "Роль", "Активный")
        self.users_tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.users_tree.column(col, width=160)
            self.users_tree.heading(col, text=col)
        self.users_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.refresh_users()

    def create_audit_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Журнал (Admin)")
        columns = ("ID", "Пользователь", "Действие", "Таблица", "Запись", "Время")
        self.audit_tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.audit_tree.column(col, width=140)
            self.audit_tree.heading(col, text=col)
        self.audit_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.refresh_audit()

    def add_document(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить документ")
        dialog.geometry("420x420")
        ttk.Label(dialog, text="Название:").pack(anchor=tk.W, padx=10, pady=5)
        title = ttk.Entry(dialog, width=40)
        title.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Тема:").pack(anchor=tk.W, padx=10, pady=5)
        theme = ttk.Entry(dialog, width=40)
        theme.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Инв. номер:").pack(anchor=tk.W, padx=10, pady=5)
        inv_num = ttk.Entry(dialog, width=40)
        inv_num.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Кол-во:").pack(anchor=tk.W, padx=10, pady=5)
        quantity = ttk.Spinbox(dialog, from_=1, to=100, width=10)
        quantity.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Полка:").pack(anchor=tk.W, padx=10, pady=5)
        shelf = ttk.Spinbox(dialog, from_=1, to=100, width=10)
        shelf.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Ячейка:").pack(anchor=tk.W, padx=10, pady=5)
        cell = ttk.Spinbox(dialog, from_=1, to=100, width=10)
        cell.pack(padx=10, pady=5)
        def save():
            try:
                db.execute_query(
                    "INSERT INTO documents (title, theme, inventory_number, quantity, shelf_id, cell_id, receipt_date) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (title.get(), theme.get(), inv_num.get(), int(quantity.get()), int(shelf.get()), int(cell.get()), datetime.now().date())
                )
                auth.log_action("ADD_DOCUMENT", "documents", None)
                self.refresh_documents()
                dialog.destroy()
                messagebox.showinfo("Успех", "Документ добавлен")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

    def delete_document(self):
        selection = self.documents_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите документ")
            return
        doc_id = self.documents_tree.item(selection[0])["values"][0]
        db.execute_query("DELETE FROM documents WHERE id = %s", (doc_id,))
        auth.log_action("DELETE_DOCUMENT", "documents", doc_id)
        self.refresh_documents()
        messagebox.showinfo("Успех", "Документ удален")

    def add_subscriber(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить абонента")
        dialog.geometry("350x250")
        ttk.Label(dialog, text="ФИО:").pack(anchor=tk.W, padx=10, pady=5)
        name = ttk.Entry(dialog, width=35)
        name.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Отдел:").pack(anchor=tk.W, padx=10, pady=5)
        dept = ttk.Entry(dialog, width=35)
        dept.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Телефон:").pack(anchor=tk.W, padx=10, pady=5)
        phone = ttk.Entry(dialog, width=35)
        phone.pack(padx=10, pady=5)
        def save():
            try:
                db.execute_query(
                    "INSERT INTO subscribers (full_name, department, phone) VALUES (%s, %s, %s)",
                    (name.get(), dept.get(), phone.get())
                )
                auth.log_action("ADD_SUBSCRIBER", "subscribers", None)
                self.refresh_subscribers()
                dialog.destroy()
                messagebox.showinfo("Успех", "Абонент добавлен")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

    def delete_subscriber(self):
        selection = self.subscribers_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите абонента")
            return
        sub_id = self.subscribers_tree.item(selection[0])["values"][0]
        db.execute_query("DELETE FROM subscribers WHERE id = %s", (sub_id,))
        auth.log_action("DELETE_SUBSCRIBER", "subscribers", sub_id)
        self.refresh_subscribers()
        messagebox.showinfo("Успех", "Абонент удален")

    def add_access(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Зафиксировать обращение")
        dialog.geometry("360x220")
        ttk.Label(dialog, text="Документ:").pack(anchor=tk.W, padx=10, pady=5)
        docs = db.fetch_all("SELECT id, title FROM documents")
        doc_var = tk.StringVar()
        doc_combo = ttk.Combobox(dialog, textvariable=doc_var, values=[f"{d[0]}: {d[1]}" for d in docs], width=40)
        doc_combo.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Абонент:").pack(anchor=tk.W, padx=10, pady=5)
        subs = db.fetch_all("SELECT id, full_name FROM subscribers")
        sub_var = tk.StringVar()
        sub_combo = ttk.Combobox(dialog, textvariable=sub_var, values=[f"{s[0]}: {s[1]}" for s in subs], width=40)
        sub_combo.pack(padx=10, pady=5)
        def save():
            try:
                doc_id = int(doc_var.get().split(":")[0])
                sub_id = int(sub_var.get().split(":")[0])
                db.execute_query(
                    "INSERT INTO accesses (document_id, subscriber_id, access_date) VALUES (%s, %s, %s)",
                    (doc_id, sub_id, datetime.now().date())
                )
                auth.log_action("ADD_ACCESS", "accesses", None)
                self.refresh_accesses()
                dialog.destroy()
                messagebox.showinfo("Успех", "Обращение зафиксировано")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

    def refresh_documents(self):
        self.documents_tree.delete(*self.documents_tree.get_children())
        docs = db.fetch_all(
            "SELECT d.id, d.title, d.theme, d.inventory_number, d.quantity, d.shelf_id, d.cell_id, d.receipt_date FROM documents d"
        )
        for doc in docs:
            self.documents_tree.insert("", tk.END, values=doc)

    def refresh_subscribers(self):
        self.subscribers_tree.delete(*self.subscribers_tree.get_children())
        subs = db.fetch_all("SELECT id, full_name, department, phone FROM subscribers")
        for sub in subs:
            self.subscribers_tree.insert("", tk.END, values=sub)

    def refresh_accesses(self):
        self.accesses_tree.delete(*self.accesses_tree.get_children())
        rows = db.fetch_all(
            "SELECT a.id, d.title, s.full_name, a.access_date FROM accesses a JOIN documents d ON a.document_id = d.id JOIN subscribers s ON a.subscriber_id = s.id ORDER BY a.access_date DESC"
        )
        for row in rows:
            self.accesses_tree.insert("", tk.END, values=row)

    def refresh_users(self):
        self.users_tree.delete(*self.users_tree.get_children())
        users = db.fetch_all("SELECT id, username, full_name, role, active FROM users")
        for user in users:
            self.users_tree.insert("", tk.END, values=user)

    def refresh_audit(self):
        self.audit_tree.delete(*self.audit_tree.get_children())
        audit = db.fetch_all(
            "SELECT al.id, u.full_name, al.action, al.table_name, al.record_id, al.timestamp FROM audit_log al JOIN users u ON al.user_id = u.id ORDER BY al.timestamp DESC LIMIT 100"
        )
        for log in audit:
            self.audit_tree.insert("", tk.END, values=log)

    def show_archive_report(self):
        q = ArchiveQueries(db)
        text = q.get_archive_report()
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, text)
        auth.log_action("VIEW_REPORT", None, None)

    def show_subscriber_report(self):
        dept = simpledialog.askstring("Справка", "Введите отдел:")
        if dept:
            q = ArchiveQueries(db)
            text = q.get_subscriber_report(dept)
            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(1.0, text)
            auth.log_action("VIEW_SUBSCRIBER_REPORT", None, None)

    def query_most_requested(self):
        q = ArchiveQueries(db)
        result = q.get_most_requested_document()
        self.query_text.delete(1.0, tk.END)
        self.query_text.insert(1.0, f"Самый требуемый документ:\n{result[0]} — {result[1]}")
        auth.log_action("QUERY_MOST_REQUESTED", None, None)

    def query_max_quantity(self):
        q = ArchiveQueries(db)
        result = q.get_max_quantity_document()
        self.query_text.delete(1.0, tk.END)
        self.query_text.insert(1.0, f"Документ с максимальным количеством:\n{result[0]} — {result[1]}")
        auth.log_action("QUERY_MAX_QUANTITY", None, None)

    def query_most_active(self):
        q = ArchiveQueries(db)
        result = q.get_most_requesting_department()
        self.query_text.delete(1.0, tk.END)
        self.query_text.insert(1.0, f"Самый активный отдел:\n{result[0]} — {result[1]}")
        auth.log_action("QUERY_MOST_ACTIVE", None, None)

    def logout(self):
        auth.logout()
        self.root.destroy()

    def about(self):
        messagebox.showinfo("О программе", "Система управления техническим архивом\nВерсия 1.0")
    def add_user(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить пользователя")
        dialog.geometry("350x280")
        ttk.Label(dialog, text="Логин:").pack(anchor=tk.W, padx=10, pady=5)
        login = ttk.Entry(dialog, width=30)
        login.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Пароль:").pack(anchor=tk.W, padx=10, pady=5)
        password = ttk.Entry(dialog, width=30, show="*")
        password.pack(padx=10, pady=5)
        ttk.Label(dialog, text="ФИО:").pack(anchor=tk.W, padx=10, pady=5)
        name = ttk.Entry(dialog, width=30)
        name.pack(padx=10, pady=5)
        ttk.Label(dialog, text="Роль:").pack(anchor=tk.W, padx=10, pady=5)
        role = ttk.Combobox(dialog, values=["admin", "operator", "viewer"], width=28)
        role.pack(padx=10, pady=5)
        def save():
            try:
                db.execute_query(
                    "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, %s)",
                    (login.get(), password.get(), name.get(), role.get())
                )
                auth.log_action("ADD_USER", "users", None)
                self.refresh_users()
                dialog.destroy()
                messagebox.showinfo("Успех", "Пользователь добавлен")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

