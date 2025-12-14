-- init_db.sql
DROP DATABASE IF EXISTS archive_db;
CREATE DATABASE archive_db ENCODING 'UTF8';
\c archive_db
SET client_encoding = 'UTF8';

CREATE TABLE shelves (
    id SERIAL PRIMARY KEY,
    shelf_number INTEGER UNIQUE NOT NULL
);

CREATE TABLE cells (
    id SERIAL PRIMARY KEY,
    shelf_id INTEGER NOT NULL REFERENCES shelves(id) ON DELETE CASCADE,
    cell_number INTEGER NOT NULL,
    UNIQUE(shelf_id, cell_number)
);

CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    theme VARCHAR(255) NOT NULL,
    inventory_number VARCHAR(50) UNIQUE NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    shelf_id INTEGER REFERENCES shelves(id) ON DELETE SET NULL,
    cell_id INTEGER REFERENCES cells(id) ON DELETE SET NULL,
    receipt_date DATE NOT NULL
);

CREATE TABLE subscribers (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    department VARCHAR(255) NOT NULL,
    phone VARCHAR(20)
);

CREATE TABLE accesses (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    subscriber_id INTEGER NOT NULL REFERENCES subscribers(id) ON DELETE CASCADE,
    access_date DATE NOT NULL
);

CREATE INDEX idx_documents_theme ON documents(theme);
CREATE INDEX idx_documents_inventory ON documents(inventory_number);
CREATE INDEX idx_accesses_document ON accesses(document_id);
CREATE INDEX idx_accesses_subscriber ON accesses(subscriber_id);
CREATE INDEX idx_accesses_date ON accesses(access_date);

INSERT INTO shelves (shelf_number) VALUES (1), (2), (3), (4), (5);

INSERT INTO cells (shelf_id, cell_number) VALUES
(1, 1), (1, 2), (1, 3), (1, 4), (1, 5),
(2, 1), (2, 2), (2, 3),
(3, 1), (3, 2), (3, 3);

INSERT INTO subscribers (full_name, department, phone) VALUES
('Иванов Сергей Петрович', 'Отдел главного конструктора', '+7-812-555-01-01'),
('Петров Антон Викторович', 'Отдел эксплуатации', '+7-812-555-02-02'),
('Сидорова Мария Игоревна', 'Планово-производственный отдел', '+7-812-555-03-03'),
('Кузнецов Алексей Николаевич', 'Отдел автоматизации и связи', '+7-812-555-04-04');

INSERT INTO documents (title, theme, inventory_number, quantity, shelf_id, cell_id, receipt_date) VALUES
('Рабочий чертеж узла крепления трубопровода', 'Конструкторская документация', 'INV-0001', 5, 1, 1, '2025-03-12'),
('Спецификация на щит управления', 'Конструкторская документация', 'INV-0002', 3, 1, 2, '2025-03-18'),
('Инструкция по эксплуатации насосной станции', 'Эксплуатационная документация', 'INV-0101', 4, 2, 1, '2025-04-02'),
('Акт ввода в эксплуатацию линии розлива', 'Отчетная документация', 'INV-0205', 2, 2, 2, '2025-04-15');

INSERT INTO accesses (document_id, subscriber_id, access_date) VALUES
(1, 1, '2025-05-05'),
(1, 2, '2025-05-06'),
(2, 1, '2025-05-07'),
(3, 2, '2025-05-10'),
(3, 3, '2025-05-11'),
(4, 3, '2025-05-12'),
(1, 4, '2025-05-13'),
(2, 4, '2025-05-14'),
(3, 1, '2025-05-15'),
(4, 2, '2025-05-16');
