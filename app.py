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

@app.route("/", methods=["GET"])
def index():
    init_db()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM `user`" if USE_MYSQL else "SELECT id, name FROM user")
    users = cur.fetchall()
    conn.close()
    db_type = "MySQL 8 (Docker)" if USE_MYSQL else "SQLite (Cloud)"
    rows = "".join(
        f"""<tr>
            <td>{u['id']}</td>
            <td>{u['name']}</td>
            <td>
                <form method="POST" action="/delete/{u['id']}" style="margin:0">
                    <button type="submit">Xoa</button>
                </form>
            </td>
        </tr>"""
        for u in users
    )
    return f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <title>De 03 - Quan ly User</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; padding: 0 16px; }}
            form.add {{ display: flex; gap: 8px; margin: 16px 0; }}
            input[type=text] {{ flex: 1; padding: 8px; }}
            button {{ padding: 6px 14px; cursor: pointer; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background-color: #f4f4f4; }}
        </style>
    </head>
    <body>
        <h1>Danh sach User - De 03</h1>
        <p>Database dang dung: <strong>{db_type}</strong></p>
        <form class="add" method="POST" action="/add">
            <input type="text" name="name" placeholder="Nhap ten user moi..." required>
            <button type="submit">Them user</button>
        </form>
        <table>
            <tr><th>ID</th><th>Name</th><th>Thao tac</th></tr>
            {rows}
        </table>
    </body>
    </html>
    """

@app.route("/add", methods=["POST"])
def add_user():
    name = request.form.get("name", "").strip()
    if name:
        init_db()
        conn = get_db()
        cur = conn.cursor()
        if USE_MYSQL:
            cur.execute("INSERT INTO `user` (name) VALUES (%s)", (name,))
        else:
            cur.execute("INSERT INTO user (name) VALUES (?)", (name,))
        conn.commit()
        conn.close()
    return redirect("/")

@app.route("/delete/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    init_db()
    conn = get_db()
    cur = conn.cursor()
    if USE_MYSQL:
        cur.execute("DELETE FROM `user` WHERE id = %s", (user_id,))
    else:
        cur.execute("DELETE FROM user WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
