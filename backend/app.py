import os
import socket
import time

import psycopg2
from flask import Flask, jsonify, request
from psycopg2.extras import RealDictCursor

app = Flask(__name__)


def get_conn():
    """Open a new connection. Settings come from environment variables."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "database"),
        dbname=os.getenv("DB_NAME", "examdb"),
        user=os.getenv("DB_USER", "examuser"),
        password=os.getenv("DB_PASS", "exampass"),
    )


def wait_for_db(retries=30):
    """The DB container may still be starting, so retry for a while."""
    for _ in range(retries):
        try:
            get_conn().close()
            return
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("Database not reachable")


def query(sql, params=(), fetch=None):
    conn = get_conn()
    try:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            if fetch == "all":
                return cur.fetchall()
            if fetch == "one":
                return cur.fetchone()
    finally:
        conn.close()


TABLES = ("projects", "members")
PRIORITIES = ("low", "medium", "high")
COLS = "id, title, done, priority, owner, release, due_date"


def init_db():
    wait_for_db()
    query("CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title VARCHAR(200) NOT NULL, "
          "done BOOLEAN NOT NULL DEFAULT FALSE, created_at TIMESTAMP NOT NULL DEFAULT NOW())")
    # Upgrades the mid-term table without losing its data.
    for col, default in (("priority", "medium"), ("owner", ""), ("release", "v1.0"), ("due_date", "")):
        query(f"ALTER TABLE tasks ADD COLUMN IF NOT EXISTS {col} VARCHAR(50) NOT NULL DEFAULT '{default}'")

    for table in TABLES:
        query(f"CREATE TABLE IF NOT EXISTS {table} (id SERIAL PRIMARY KEY, "
              "name VARCHAR(100) NOT NULL, info VARCHAR(200) NOT NULL DEFAULT '')")


if not os.getenv("SKIP_DB_INIT"):
    init_db()


@app.get("/api/health")
def health():
    # Used by the Load Balancer. Deliberately does not touch the DB.
    return jsonify(status="ok")


@app.get("/api/info")
def info():
    # Shows WHICH server answered. Proves load balancing works.
    return jsonify(host=socket.gethostname())


@app.get("/api/tasks")
def list_tasks():
    rows = query(f"SELECT {COLS} FROM tasks ORDER BY id", fetch="all")
    return jsonify(rows)


@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    priority = data.get("priority", "medium")
    if not title:
        return jsonify(error="Title is required"), 400
    if priority not in PRIORITIES:
        return jsonify(error="Invalid priority"), 400
    owner = str(data.get("owner", "")).strip()[:50]
    release = str(data.get("release", "")).strip()[:50] or "v1.0"
    row = query(
        f"INSERT INTO tasks (title, priority, owner, release, due_date) VALUES (%s, %s, %s, %s, %s) RETURNING {COLS}",
        (title[:200], priority, owner, release, str(data.get("due_date", ""))[:10]),
        fetch="one",
    )
    return jsonify(row), 201


# Projects and team members work the same way, so they share these routes.
@app.get("/api/<any(projects, members):table>")
def list_items(table):
    return jsonify(query(f"SELECT id, name, info FROM {table} ORDER BY id", fetch="all"))


@app.post("/api/<any(projects, members):table>")
def add_item(table):
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()[:100]
    if not name:
        return jsonify(error="Name is required"), 400
    row = query(f"INSERT INTO {table} (name, info) VALUES (%s, %s) RETURNING id, name, info",
                (name, str(data.get("info", "")).strip()[:200]), fetch="one")
    return jsonify(row), 201


@app.delete("/api/<any(projects, members):table>/<int:item_id>")
def delete_item(table, item_id):
    query(f"DELETE FROM {table} WHERE id = %s", (item_id,))
    return "", 204


@app.get("/api/stats")
def stats():
    row = query("SELECT COUNT(*) AS total, COUNT(*) FILTER (WHERE done) AS done, "
                "COUNT(*) FILTER (WHERE priority = 'high' AND NOT done) AS urgent FROM tasks", fetch="one")
    return jsonify(row)


@app.put("/api/tasks/<int:task_id>")
def toggle_task(task_id):
    row = query(
        f"UPDATE tasks SET done = NOT done WHERE id = %s RETURNING {COLS}",
        (task_id,),
        fetch="one",
    )
    return (jsonify(row), 200) if row else (jsonify(error="Not found"), 404)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    query("DELETE FROM tasks WHERE id = %s", (task_id,))
    return "", 204
