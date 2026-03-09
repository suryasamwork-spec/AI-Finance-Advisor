import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "expenses.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            category TEXT,
            description TEXT,
            amount REAL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT,
            amount REAL
        )
    ''')
    conn.commit()
    conn.close()

def add_expense(date, category, description, amount):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO expenses (date, category, description, amount) VALUES (?, ?, ?, ?)',
              (date, category, description, amount))
    conn.commit()
    conn.close()

def get_expenses():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query('SELECT * FROM expenses', conn)
    conn.close()
    return df

def delete_expense(expense_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM expenses WHERE id=?', (expense_id,))
    conn.commit()
    conn.close()

def set_budget(month, amount):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # check if budget for month exists
    c.execute('SELECT * FROM budget WHERE month=?', (month,))
    if c.fetchone():
        c.execute('UPDATE budget SET amount=? WHERE month=?', (amount, month))
    else:
        c.execute('INSERT INTO budget (month, amount) VALUES (?, ?)', (month, amount))
    conn.commit()
    conn.close()

def get_budget(month):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT amount FROM budget WHERE month=?', (month,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else 0.0
