import sqlite3
from pathlib import Path

path = Path('flowers_store.db')
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('PRAGMA foreign_keys = ON;')
cur.execute('''
CREATE TABLE IF NOT EXISTS Categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT
);
''')
cur.execute('''
CREATE TABLE IF NOT EXISTS Flowers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL,
    color TEXT,
    FOREIGN KEY(category_id) REFERENCES Categories(id)
);
''')
cur.executemany('INSERT INTO Categories (name, description) VALUES (?, ?);', [
    ('Roses', 'ดอกกุหลาบ เหมาะสำหรับมอบให้คนรักและงานพิเศษ'),
    ('Orchids', 'ดอกกล้วยไม้ เหมาะสำหรับของขวัญและตกแต่งบ้าน'),
    ('Sunflowers', 'ดอกทานตะวัน โดดเด่นด้วยสีเหลืองสดใส')
])
cur.executemany('INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?);', [
    ('Red Rose Bouquet', 1, 699.0, 12, 'แดง'),
    ('White Orchid Vase', 2, 850.0, 8, 'ขาว'),
    ('Sunny Sunflower Basket', 3, 520.0, 15, 'เหลือง'),
    ('Pink Rose Bundle', 1, 430.0, 20, 'ชมพู'),
    ('Purple Orchid Spray', 2, 920.0, 5, 'ม่วง')
])
conn.commit()
conn.close()
print('Created', path.resolve())
