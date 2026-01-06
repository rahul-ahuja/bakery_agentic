import sqlite3
from config import order_database_path


def create_order_table():
    # Connect to database (creates file if it doesn't exist)
    with sqlite3.connect(order_database_path) as conn:
        cursor = conn.cursor()

    # Create table with IF NOT EXISTS
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_number INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                email TEXT NOT NULL,
                due_date TIMESTAMP,
                job_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                currency TEXT NOT NULL,
                vat_percentage REAL NOT NULL
            )
        ''')

        # Commit changes and close connection
        conn.commit()


def insert_order(customer, email, due_date, job_type, quantity, currency, vat_percentage):
    """Insert a new order into the orders table."""
    with sqlite3.connect(order_database_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO orders (customer, email, due_date, job_type, quantity, currency, vat_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (customer, email, due_date, job_type, quantity, currency, vat_percentage))
        
        conn.commit()
        
        # Get the auto-generated order_number
        order_number = cursor.lastrowid
        return order_number    