import sqlite3
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'users.db')

def init_db():
    print(f"[*] Attemping to connect to database: {DB_PATH}")
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        
        # Create orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                items TEXT NOT NULL,
                total_amount REAL NOT NULL,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'Processing'
            )
        ''')
        
        # Check if 'status' column already exists in existing orders table
        cursor.execute("PRAGMA table_info(orders)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'status' not in columns:
            print("[!] Adding 'status' column to orders table...")
            cursor.execute("ALTER TABLE orders ADD COLUMN status TEXT DEFAULT 'Processing'")
            print("[+] Database status column added successfully!")
            
        conn.commit()
        conn.close()
        print("[+] Database initialization and connection successful.")
        return True
    except Exception as e:
        print(f"[!] Database Error: {e}")
        return False

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def send_static(path):
    return send_from_directory('.', path)

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()
    if not data or not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'All fields are required'}), 400
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
            (data['name'], data['email'], data['password'])
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return jsonify({'message': 'Account successfully created!', 'id': user_id}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email already exists'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, name, email FROM users WHERE email = ? AND password = ?',
            (data['email'], data['password'])
        )
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return jsonify({
                'message': 'Successfully logged in!',
                'user': {'id': user[0], 'name': user[1], 'email': user[2]}
            }), 200
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/place_order', methods=['POST'])
def place_order():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('items') or not data.get('total_amount'):
        return jsonify({'error': 'Missing order data'}), 400
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO orders (username, items, total_amount, order_date) VALUES (?, ?, ?, ?)',
            (data['username'], str(data['items']), data['total_amount'], data.get('order_date'))
        )
        conn.commit()
        order_id = cursor.lastrowid
        conn.close()
        return jsonify({'message': 'Order successfully stored!', 'order_id': order_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_orders', methods=['GET'])
def get_orders():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, items, total_amount, order_date, status FROM orders ORDER BY order_date DESC')
        orders = cursor.fetchall()
        conn.close()
        
        # Transform into a list of dictionaries for easier consumption in JS
        order_list = []
        for row in orders:
            order_list.append({
                'id': row[0],
                'username': row[1],
                'items': row[2],
                'total_amount': row[3],
                'date': row[4],
                'status': row[5]
            })
        return jsonify(order_list), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_order_status', methods=['POST'])
def update_order_status():
    data = request.get_json()
    if not data or not data.get('order_id') or not data.get('status'):
        return jsonify({'error': 'Missing data'}), 400
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('UPDATE orders SET status = ? WHERE id = ?', (data['status'], data['order_id']))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Status updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete_order', methods=['POST'])
def delete_order():
    data = request.get_json()
    if not data or not data.get('order_id'):
        return jsonify({'error': 'Missing order_id'}), 400
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM orders WHERE id = ?', (data['order_id'],))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Order deleted successfully!'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*40)
    print("      PIZZA WEBSITE BACKEND SHELL")
    print("="*40)
    
    # Manual command handling
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd == 'init':
            print("[*] Running manual database initialization...")
            init_db()
            print("[+] Done.")
            sys.exit(0)
        elif cmd == 'check':
            print("[*] Checking database status...")
            if init_db():
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("SELECT count(*) FROM users")
                u_count = cursor.fetchone()[0]
                cursor.execute("SELECT count(*) FROM orders")
                o_count = cursor.fetchone()[0]
                print(f"[+] Records found: {u_count} Users, {o_count} Orders")
                conn.close()
            sys.exit(0)

    # Default: Start Server
    if init_db():
        print("\n[*] Starting Flask Server...")
        print(f"[*] Local URL: http://127.0.0.1:5000")
        print("[*] Network URL: http://0.0.0.0:5000")
        print("[*] Press Ctrl+C to stop the server\n")
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        print("[!] Critical Failure: Could not connect to database. Server aborted.")
        sys.exit(1)
