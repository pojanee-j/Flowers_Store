import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'change-me-for-production'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'flowers_store.db')

init_done = False


def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS Categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        );
        '''
    )
    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS Flowers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            color TEXT,
            FOREIGN KEY(category_id) REFERENCES Categories(id) ON DELETE CASCADE
        );
        '''
    )
    conn.commit()
    conn.close()


@app.before_request
def setup_database():
    global init_done
    if not init_done:
        init_db()
        init_done = True


def query_db(query, args=(), one=False):
    conn = get_db_connection()
    cur = conn.execute(query, args)
    rows = cur.fetchall()
    conn.close()
    return (rows[0] if rows else None) if one else rows


def execute_db(query, args=()):
    conn = get_db_connection()
    cur = conn.execute(query, args)
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id


@app.route('/')
def home():
    flowers = query_db(
        '''
        SELECT f.id, f.name, f.price, f.stock, f.color, f.category_id, c.name AS category_name
        FROM Flowers f
        LEFT JOIN Categories c ON f.category_id = c.id
        ORDER BY f.id DESC
        '''
    )
    categories = query_db('SELECT * FROM Categories ORDER BY id DESC')
    return render_template('index.html', mode='home', flowers=flowers, categories=categories)


@app.route('/category/add', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if not name:
            flash('กรุณากรอกชื่อหมวดหมู่', 'error')
        else:
            execute_db('INSERT INTO Categories (name, description) VALUES (?, ?)', (name, description))
            flash('เพิ่มหมวดหมู่เรียบร้อยแล้ว', 'success')
            return redirect(url_for('home'))
    return render_template('index.html', mode='category_form', form_title='เพิ่มหมวดหมู่', action_url=url_for('add_category'), category=None)


@app.route('/category/edit/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    category = query_db('SELECT * FROM Categories WHERE id = ?', (category_id,), one=True)
    if not category:
        flash('ไม่พบหมวดหมู่นี้', 'error')
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if not name:
            flash('กรุณากรอกชื่อหมวดหมู่', 'error')
        else:
            execute_db('UPDATE Categories SET name = ?, description = ? WHERE id = ?', (name, description, category_id))
            flash('แก้ไขหมวดหมู่เรียบร้อยแล้ว', 'success')
            return redirect(url_for('home'))
    return render_template('index.html', mode='category_form', form_title='แก้ไขหมวดหมู่', action_url=url_for('edit_category', category_id=category_id), category=category)


@app.route('/category/delete/<int:category_id>')
def delete_category(category_id):
    execute_db('DELETE FROM Categories WHERE id = ?', (category_id,))
    flash('ลบหมวดหมู่เรียบร้อยแล้ว', 'success')
    return redirect(url_for('home'))


@app.route('/flower/add', methods=['GET', 'POST'])
def add_flower():
    categories = query_db('SELECT * FROM Categories ORDER BY name')
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category_id = request.form.get('category_id')
        price = request.form.get('price', '').strip()
        stock = request.form.get('stock', '').strip()
        color = request.form.get('color', '').strip()
        if not name or not category_id or not price or not stock:
            flash('กรุณากรอกข้อมูลสินค้าให้ครบถ้วน', 'error')
        else:
            execute_db('INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?)',
                       (name, category_id, float(price), int(stock), color))
            flash('เพิ่มสินค้าสำเร็จ', 'success')
            return redirect(url_for('home'))
    return render_template('index.html', mode='flower_form', form_title='เพิ่มสินค้า', action_url=url_for('add_flower'), flower=None, categories=categories)


@app.route('/flower/edit/<int:flower_id>', methods=['GET', 'POST'])
def edit_flower(flower_id):
    flower = query_db('SELECT * FROM Flowers WHERE id = ?', (flower_id,), one=True)
    categories = query_db('SELECT * FROM Categories ORDER BY name')
    if not flower:
        flash('ไม่พบสินค้านี้', 'error')
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category_id = request.form.get('category_id')
        price = request.form.get('price', '').strip()
        stock = request.form.get('stock', '').strip()
        color = request.form.get('color', '').strip()
        if not name or not category_id or not price or not stock:
            flash('กรุณากรอกข้อมูลสินค้าให้ครบถ้วน', 'error')
        else:
            execute_db('UPDATE Flowers SET name = ?, category_id = ?, price = ?, stock = ?, color = ? WHERE id = ?',
                       (name, category_id, float(price), int(stock), color, flower_id))
            flash('แก้ไขสินค้าสำเร็จ', 'success')
            return redirect(url_for('home'))
    return render_template('index.html', mode='flower_form', form_title='แก้ไขสินค้า', action_url=url_for('edit_flower', flower_id=flower_id), flower=flower, categories=categories)


@app.route('/flower/delete/<int:flower_id>')
def delete_flower(flower_id):
    execute_db('DELETE FROM Flowers WHERE id = ?', (flower_id,))
    flash('ลบสินค้าสำเร็จ', 'success')
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
