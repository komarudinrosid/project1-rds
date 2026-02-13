import os
import psycopg2
from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", 5432),
        connect_timeout=3  # biar ga nge-hang lama
    )

def init_db():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS teman (
                id SERIAL PRIMARY KEY,
                nama VARCHAR(100) NOT NULL,
                umur INT NOT NULL,
                kelas VARCHAR(50) NOT NULL
            )
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("DB INIT ERROR:", e)

init_db()

# ================= ROUTES =================

@app.route("/")
def index():
    teman = []
    db_error = None

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, nama, umur, kelas FROM teman ORDER BY id")
        teman = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        db_error = "Database tidak tersedia. Aplikasi tetap bisa dibuka."

    return render_template("index.html", teman=teman, db_error=db_error)

@app.route("/add", methods=["POST"])
def add_teman():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO teman (nama, umur, kelas) VALUES (%s, %s, %s)",
            (
                request.form["nama"],
                request.form["umur"],
                request.form["kelas"]
            )
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("ADD ERROR:", e)

    return redirect(url_for("index"))

@app.route("/edit/<int:id>", methods=["POST"])
def edit_teman(id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE teman SET nama=%s, umur=%s, kelas=%s WHERE id=%s",
            (
                request.form["nama"],
                request.form["umur"],
                request.form["kelas"],
                id
            )
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("EDIT ERROR:", e)

    return redirect(url_for("index"))

@app.route("/delete/<int:id>")
def delete_teman(id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM teman WHERE id=%s", (id,))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("DELETE ERROR:", e)

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
