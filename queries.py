from database import db

class ArchiveQueries:
    def __init__(self, _db):
        self.db = _db

    @staticmethod
    def get_most_requested_document():
        query = """
        SELECT d.title, COUNT(a.id) AS request_count
        FROM documents d
        LEFT JOIN accesses a ON d.id = a.document_id
        GROUP BY d.id, d.title
        ORDER BY request_count DESC
        LIMIT 1
        """
        result = db.fetch_one(query)
        return result if result else ("Нет данных", 0)

    @staticmethod
    def get_document_count_by_theme(theme):
        query = """
        SELECT COUNT(*) AS doc_count
        FROM documents
        WHERE theme = %s
        """
        result = db.fetch_one(query, (theme,))
        return result[0] if result else 0

    @staticmethod
    def get_theme_by_document(doc_title):
        query = """
        SELECT theme
        FROM documents
        WHERE title = %s
        LIMIT 1
        """
        result = db.fetch_one(query, (doc_title,))
        return result[0] if result else None

    @staticmethod
    def get_max_quantity_document():
        query = """
        SELECT title, quantity
        FROM documents
        WHERE quantity = (SELECT MAX(quantity) FROM documents)
        LIMIT 1
        """
        result = db.fetch_one(query)
        return result if result else ("Нет данных", 0)

    @staticmethod
    def get_most_requesting_department():
        query = """
        SELECT s.department, COUNT(a.id) AS access_count
        FROM subscribers s
        LEFT JOIN accesses a ON s.id = a.subscriber_id
        GROUP BY s.id, s.department
        ORDER BY access_count DESC
        LIMIT 1
        """
        result = db.fetch_one(query)
        return result if result else ("Нет данных", 0)

    @staticmethod
    def get_last_subscriber_by_document(doc_id):
        query = """
        SELECT s.full_name
        FROM subscribers s
        JOIN accesses a ON s.id = a.subscriber_id
        WHERE a.document_id = %s
        ORDER BY a.access_date DESC
        LIMIT 1
        """
        result = db.fetch_one(query, (doc_id,))
        return result[0] if result else None

    @staticmethod
    def get_all_themes():
        results = db.fetch_all("SELECT DISTINCT theme FROM documents ORDER BY theme")
        return [r[0] for r in results] if results else []

    def get_archive_report(self):
        total = db.fetch_one("SELECT COUNT(*) FROM documents")
        total_count = total[0] if total else 0
        rows = db.fetch_all(
            """
            SELECT d.title, d.quantity, d.receipt_date, s.shelf_number, c.cell_number
            FROM documents d
            LEFT JOIN shelves s ON d.shelf_id = s.id
            LEFT JOIN cells c ON d.cell_id = c.id
            WHERE d.receipt_date >= CURRENT_DATE - INTERVAL '30 days'
            ORDER BY d.receipt_date DESC
            """
        )
        lines = [f"Всего документов: {total_count}", ""]
        if rows:
            lines.append("Поступления за 30 дней:")
            for t, q, dt, sh, cl in rows:
                lines.append(f"- {dt}: {t} x{q} (полка {sh}, ячейка {cl})")
        else:
            lines.append("За 30 дней поступлений не было")
        return "\n".join(lines)

    def get_subscriber_report(self, department):
        rows = db.fetch_all(
            """
            SELECT full_name, phone, COUNT(a.id) AS access_count
            FROM subscribers
            LEFT JOIN accesses a ON subscribers.id = a.subscriber_id
            WHERE department = %s
            GROUP BY subscribers.id, full_name, phone
            ORDER BY access_count DESC
            """,
            (department,)
        )
        if not rows:
            return "Нет данных"
        lines = [f"Отдел: {department}", ""]
        for name, phone, cnt in rows:
            lines.append(f"- {name} ({phone}) — {cnt}")
        return "\n".join(lines)
