from flask import Flask, request, redirect, url_for, render_template_string, abort
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("tree_records.db")

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tree Registration</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: Arial, sans-serif; background: #f3f6f2; color: #203126; }
    header { background: #205b3b; color: white; padding: 22px 16px; }
    header h1 { margin: 0 0 6px; font-size: 24px; }
    header p { margin: 0; color: #e2f1e6; }
    main { width: min(760px, 100%); margin: 18px auto; padding: 0 14px 32px; }
    .card { background: white; border-radius: 14px; padding: 18px; margin-bottom: 16px;
            box-shadow: 0 2px 10px #17351b12; }
    h2 { font-size: 19px; margin: 0 0 14px; }
    label { display: block; font-weight: 600; margin: 13px 0 6px; }
    input, select, textarea { width: 100%; padding: 12px; border: 1px solid #bdcbbf;
      border-radius: 8px; font: inherit; background: #fff; }
    textarea { min-height: 76px; resize: vertical; }
    button { width: 100%; border: 0; border-radius: 9px; padding: 13px;
      background: #205b3b; color: white; font-size: 16px; font-weight: 700; margin-top: 17px; }
    button:hover { background: #17452c; }
    .success { background: #e6f6e9; border: 1px solid #9acda4; padding: 12px;
      border-radius: 9px; margin-bottom: 15px; }
    .record { border-top: 1px solid #e4eae5; padding: 13px 0; }
    .record:first-of-type { border-top: 0; }
    .id { font-family: monospace; font-weight: 700; color: #205b3b; overflow-wrap: anywhere; }
    .muted { color: #66756a; font-size: 14px; }
    .tag { display: inline-block; background: #fff2d8; color: #76500b; padding: 3px 8px;
      border-radius: 20px; font-size: 12px; margin-left: 5px; }
    a { color: #205b3b; }
    @media (min-width: 650px) { .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0 14px; } }
  </style>
</head>
<body>
<header>
  <h1>Tree Registration</h1>
  <p>Register a tree and open its saved record using its unique ID.</p>
</header>
<main>
  {% if saved_id %}
  <div class="success">
    <strong>Record saved successfully.</strong><br>
    New tree ID: <span class="id">{{ saved_id }}</span><br>
    <a href="{{ url_for('view_record', tree_id=saved_id) }}">Open this saved record</a>
  </div>
  {% endif %}

  {% if error %}
  <div class="success" style="background:#fff0ed;border-color:#e5aaa0">{{ error }}</div>
  {% endif %}

  <section class="card">
    <h2>Register a tree</h2>
    <form method="post" action="{{ url_for('create_record') }}">
      <div class="grid">
        <div>
          <label for="species">Tree species *</label>
          <input id="species" name="species" placeholder="e.g. Neem" required maxlength="100">
        </div>
        <div>
          <label for="location">Location / site *</label>
          <input id="location" name="location" placeholder="e.g. Plot A, north side" required maxlength="160">
        </div>
      </div>
      <label for="health">Initial health *</label>
      <select id="health" name="health" required>
        <option value="">Select health status</option>
        <option>Healthy</option>
        <option>Needs observation</option>
        <option>Unhealthy</option>
        <option>Unknown</option>
      </select>
      <label for="notes">Notes (optional)</label>
      <textarea id="notes" name="notes" placeholder="Add observations, if any"></textarea>
      <button type="submit">Save tree record</button>
    </form>
    <p class="muted">A unique ID is generated automatically when you save.</p>
  </section>

  <section class="card">
    <h2>Saved tree records ({{ records|length }})</h2>
    {% for r in records %}
      <div class="record">
        <div class="id">{{ r["tree_id"] }}</div>
        <strong>{{ r["species"] }}</strong> — {{ r["location"] }}<br>
        <span class="muted">Initial health: {{ r["health"] }} · {{ r["created_at"] }}</span>
        {% if r["simulated"] %}<span class="tag">SIMULATED</span>{% endif %}
        <br><a href="{{ url_for('view_record', tree_id=r['tree_id']) }}">Open record</a>
      </div>
    {% else %}
      <p class="muted">No records yet.</p>
    {% endfor %}
  </section>
</main>
</body>
</html>
"""

DETAIL = """
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tree record</title>
<style>
body{font-family:Arial,sans-serif;background:#f3f6f2;color:#203126;margin:0;padding:18px}
main{max-width:650px;margin:auto;background:white;padding:20px;border-radius:14px}
h1{font-size:23px}.id{font-family:monospace;color:#205b3b;font-weight:bold;overflow-wrap:anywhere}
p{line-height:1.5}a{color:#205b3b}
</style></head><body><main>
<h1>Saved tree record</h1>
<p class="id">{{ r["tree_id"] }}</p>
<p><b>Species:</b> {{ r["species"] }}</p>
<p><b>Location:</b> {{ r["location"] }}</p>
<p><b>Initial health:</b> {{ r["health"] }}</p>
<p><b>Notes:</b> {{ r["notes"] or "None" }}</p>
<p><b>Created:</b> {{ r["created_at"] }}</p>
{% if r["simulated"] %}<p><b>Data status:</b> SIMULATED SAMPLE</p>{% endif %}
<p><a href="{{ url_for('home') }}">← Back to registration and all records</a></p>
</main></body></html>
"""

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def initialise_database():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS trees (
                tree_id TEXT PRIMARY KEY,
                species TEXT NOT NULL,
                location TEXT NOT NULL,
                health TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL,
                simulated INTEGER NOT NULL DEFAULT 0
            )
        """)
        # Two clearly labelled demonstration records make the prototype testable.
        count = con.execute("SELECT COUNT(*) FROM trees").fetchone()[0]
        if count == 0:
            samples = [
                ("Neem", "Demonstration Plot A", "Healthy", "Sample record for prototype testing."),
                ("Banyan", "Demonstration Plot B", "Needs observation", "Sample record for prototype testing.")
            ]
            for species, location, health, notes in samples:
                tree_id = "SIM-" + uuid.uuid4().hex[:8].upper()
                con.execute(
                    """INSERT INTO trees
                    (tree_id, species, location, health, notes, created_at, simulated)
                    VALUES (?, ?, ?, ?, ?, ?, 1)""",
                    (tree_id, species, location, health, notes,
                     datetime.now().strftime("%Y-%m-%d %H:%M"))
                )

@app.route("/", methods=["GET"])
def home():
    with connect() as con:
        records = con.execute("SELECT * FROM trees ORDER BY created_at DESC, tree_id DESC").fetchall()
    return render_template_string(PAGE, records=records, saved_id=request.args.get("saved"), error=request.args.get("error"))

@app.route("/register", methods=["POST"])
def create_record():
    species = request.form.get("species", "").strip()
    location = request.form.get("location", "").strip()
    health = request.form.get("health", "").strip()
    notes = request.form.get("notes", "").strip()
    if not species or not location or health not in {"Healthy", "Needs observation", "Unhealthy", "Unknown"}:
        return redirect(url_for("home", error="Please enter the species, location and a valid health status."))
    tree_id = "TREE-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6].upper()
    with connect() as con:
        con.execute(
            """INSERT INTO trees
            (tree_id, species, location, health, notes, created_at, simulated)
            VALUES (?, ?, ?, ?, ?, ?, 0)""",
            (tree_id, species, location, health, notes, datetime.now().strftime("%Y-%m-%d %H:%M"), 0)
        )
    return redirect(url_for("home", saved=tree_id))

@app.route("/tree/<tree_id>")
def view_record(tree_id):
    with connect() as con:
        record = con.execute("SELECT * FROM trees WHERE tree_id = ?", (tree_id,)).fetchone()
    if record is None:
        abort(404, description="No tree record found for this ID.")
    return render_template_string(DETAIL, r=record)

if __name__ == "__main__":
    initialise_database()
    app.run(host="0.0.0.0", port=5000, debug=False)
