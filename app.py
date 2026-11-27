import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATABASE = "comps.db"
RANKS = ["S", "A", "B", "C", "D", "F"]

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS comps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            units TEXT,
            rank TEXT,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def home():
    conn = get_db()
    if request.method == "POST":
        rank = request.form["rank"]
        if rank not in RANKS:
            rank = ""
        conn.execute(
            "INSERT INTO comps (name, units, rank, notes) VALUES (?, ?, ?, ?)",
            (request.form["name"], request.form["units"], rank,
             request.form["notes"]),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("home"))
    comps = conn.execute("SELECT * FROM comps ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", comps=comps, ranks=RANKS)

@app.route("/edit/<int:comp_id>", methods=["POST"])
def edit(comp_id):
    rank = request.form["rank"]
    if rank not in RANKS:
        rank = ""
    conn = get_db()
    conn.execute(
        "UPDATE comps SET name = ?, units = ?, rank = ?, notes = ? WHERE id = ?",
        (request.form["name"], request.form["units"], rank,
         request.form["notes"], comp_id),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("home"))

@app.route("/delete/<int:comp_id>", methods=["POST"])
def delete(comp_id):
    conn = get_db()
    conn.execute("DELETE FROM comps WHERE id = ?", (comp_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))

init_db()

if __name__ == "__main__":
    app.run(debug=True)