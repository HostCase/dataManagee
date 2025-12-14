from database import db

class Auth:
    def __init__(self):
        self.current_user = None
        self.current_role = None

    def login(self, username, password):
        try:
            result = db.fetch_one(
                "SELECT id, username, full_name, role FROM users WHERE username = %s AND password = %s AND active = TRUE",
                (username, password)
            )
            if result:
                self.current_user = result
                self.current_role = result[3]
                self.log_action("LOGIN", None, None)
                return True
            return False
        except Exception as e:
            print(f"Ошибка входа: {e}")
            return False

    def logout(self):
        if self.current_user:
            self.log_action("LOGOUT", None, None)
            self.current_user = None
            self.current_role = None

    def is_logged_in(self):
        return self.current_user is not None

    def can_edit(self):
        return self.current_role in ["admin", "operator"]

    def can_delete(self):
        return self.current_role == "admin"

    def can_view_reports(self):
        return self.current_role in ["admin", "operator"]

    def log_action(self, action, table_name, record_id):
        if self.current_user:
            try:
                db.execute_query(
                    "INSERT INTO audit_log (user_id, action, table_name, record_id) VALUES (%s, %s, %s, %s)",
                    (self.current_user[0], action, table_name, record_id)
                )
            except:
                pass

    def get_user_name(self):
        return self.current_user[2] if self.current_user else "Гость"

    def get_role_display(self):
        role_names = {"admin": "Администратор", "operator": "Оператор", "viewer": "Просмотр"}
        return role_names.get(self.current_role, self.current_role)

auth = Auth()
