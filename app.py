import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATABASE = "comps.db"
RANKS = ["S", "A", "B", "C", "D", "F"]
TYPES = ["Reroll", "Hyper Roll", "Slow Roll", "Fast 8", "Fast 9", "Flex", "Other"]
COSTS = [1, 2, 3, 4, 5]

# Only these sort choices are allowed. The text on the right goes straight
# into the SQL query, so it must never come from the user.
SORT_OPTIONS = {
    "newest": "id DESC",
    "rank": "CASE rank WHEN 'S' THEN 1 WHEN 'A' THEN 2 WHEN 'B' THEN 3 "
            "WHEN 'C' THEN 4 WHEN 'D' THEN 5 WHEN 'F' THEN 6 ELSE 7 END, "
            "name COLLATE NOCASE",
    "cost": "cost IS NULL, cost, name COLLATE NOCASE",
    "name": "name COLLATE NOCASE",
}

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
            comp_type TEXT,
            cost INTEGER,
            notes TEXT
        )
    """)
    # If comps.db already existed, add any columns it's missing
    existing = [row["name"] for row in conn.execute("PRAGMA table_info(comps)")]
    if "comp_type" not in existing:
        conn.execute("ALTER TABLE comps ADD COLUMN comp_type TEXT")
    if "cost" not in existing:
        conn.execute("ALTER TABLE comps ADD COLUMN cost INTEGER")
    conn.commit()
    conn.close()

def read_form():
    """Read and validate the comp form. Used by both add and edit."""
    rank = request.form.get("rank", "")
    if rank not in RANKS:
        rank = ""
    comp_type = request.form.get("comp_type", "")
    if comp_type not in TYPES:
        comp_type = ""
    try:
        cost = int(request.form.get("cost", ""))
    except ValueError:
        cost = None
    if cost is not None and not 1 <= cost <= 5:
        cost = None
    return (request.form["name"], request.form["units"], rank,
            comp_type, cost, request.form["notes"])

def back_home():
    """Go back to the main page, keeping the current sort choice."""
    return redirect(url_for("home", sort=request.args.get("sort", "newest")))

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO comps (name, units, rank, comp_type, cost, notes) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            read_form(),
        )
        conn.commit()
        conn.close()
        return back_home()

    sort = request.args.get("sort", "newest")
    if sort not in SORT_OPTIONS:
        sort = "newest"
    conn = get_db()
    comps = conn.execute(
        f"SELECT * FROM comps ORDER BY {SORT_OPTIONS[sort]}"
    ).fetchall()
    conn.close()
    return render_template("index.html", comps=comps, ranks=RANKS,
                           types=TYPES, costs=COSTS, sort=sort)

@app.route("/edit/<int:comp_id>", methods=["POST"])
def edit(comp_id):
    conn = get_db()
    conn.execute(
        "UPDATE comps SET name = ?, units = ?, rank = ?, comp_type = ?, "
        "cost = ?, notes = ? WHERE id = ?",
        read_form() + (comp_id,),
    )
    conn.commit()
    conn.close()
    return back_home()

@app.route("/delete/<int:comp_id>", methods=["POST"])
def delete(comp_id):
    conn = get_db()
    conn.execute("DELETE FROM comps WHERE id = ?", (comp_id,))
    conn.commit()
    conn.close()
    return back_home()

init_db()

if __name__ == "__main__":
    app.run(debug=True)