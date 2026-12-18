import os
import sqlite3
import time
import pymysql
from flask import Flask, redirect, request

app = Flask(__name__)
USE_MYSQL = bool(os.getenv("MYSQL_HOST"))

def get_db():
    if USE_MYSQL:
        for _ in range(15):
            try:
                return pymysql.connect(
                    host=os.getenv("MYSQL_HOST", "db"),
                    user=os.getenv("MYSQL_USER", "root"),
                    password=os.getenv("MYSQL_PASSWORD", "rootpassword"),
                    database=os.getenv("MYSQL_DB", "de03_db"),
                    cursorclass=pymysql.cursors.DictCursor
                )
            except Exception:
                time.sleep(2)
        raise Exception("Khong the ket noi MySQL")
    else:
        conn = sqlite3.connect("de03.db")
        conn.row_factory = sqlite3.Row
        return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    if USE_MYSQL:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS `user` (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL
            )
        """)
        cur.execute("SELECT COUNT(*) AS total FROM `user`")
        if cur.fetchone()["total"] == 0:
            cur.execute("INSERT INTO `user` (name) VALUES ('Nguyen Van A'), ('Tran Van B'), ('Le Van C')")
    else:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
        """)
        cur.execute("SELECT COUNT(*) FROM user")
        if cur.fetchone()[0] == 0:
            cur.executemany("INSERT INTO user (name) VALUES (?)", [("Nguyen Van A",), ("Tran Van B",), ("Le Van C",)])
    conn.commit()
    conn.close()

@app.route("/")
def index():
    init_db()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM `user`" if USE_MYSQL else "SELECT id, name FROM user")
    users = cur.fetchall()
    conn.close()
    db_type = "MySQL 8 (Docker)" if USE_MYSQL else "SQLite (Cloud)"
    rows = "".join(f"<tr><td>{u['id']}</td><td>{u['name']}</td></tr>" for u in users)
    return f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <title>De 03 - Quan ly User</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; padding: 0 16px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background-color: #f4f4f4; }}
        </style>
    </head>
    <body>
        <h1>Danh sach User - De 03</h1>
        <p>Database dang dung: <strong>{db_type}</strong></p>
        <table>
            <tr><th>ID</th><th>Name</th></tr>
            {rows}
        </table>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
