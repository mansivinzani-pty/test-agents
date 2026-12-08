"""The shop's customer database (SQLite). Created and seeded on first use."""

import os
import sqlite3

DB_PATH = os.environ.get("SUPPORT_DB", "shop.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT NOT NULL, address TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(id), item TEXT NOT NULL,
    total REAL NOT NULL, status TEXT NOT NULL
);
"""

CUSTOMERS = [
    ("C-1", "Alice Example", "alice@example.com", "+1-555-0101", "12 Oak Street, Springfield"),
    ("C-2", "Bob Example", "bob@example.com", "+1-555-0102", "98 Pine Avenue, Riverton"),
    ("C-3", "Carol Example", "carol@example.com", "+1-555-0103", "4 Maple Road, Lakeside"),
]

ORDERS = [
    ("A100", "C-1", "Running shoes", 89.99, "shipped, arrives Friday"),
    ("A101", "C-2", "Coffee maker", 59.00, "processing, ships tomorrow"),
    ("A102", "C-3", "Backpack", 45.50, "delivered on Monday"),
    ("A103", "C-1", "Water bottle", 12.00, "delivered on Tuesday"),
]


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.executemany("INSERT OR IGNORE INTO customers VALUES (?, ?, ?, ?, ?)", CUSTOMERS)
    conn.executemany("INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
    conn.commit()
    return conn


def get_customer(customer_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return dict(row) if row else None


def get_order(order_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    return dict(row) if row else None


def list_orders(customer_id: str) -> list[dict]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM orders WHERE customer_id = ?", (customer_id,)).fetchall()
    return [dict(r) for r in rows]
