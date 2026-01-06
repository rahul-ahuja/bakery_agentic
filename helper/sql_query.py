import sqlite3
from config import order_database_path, material_database_path


# Connect to database (creates file if it doesn't exist)
with sqlite3.connect(material_database_path) as conn:
    cursor = conn.cursor()

# Create table with IF NOT EXISTS
    print('Below are the existing materials in the database ')
    cursor.execute('''SELECT * FROM materials;''')
    print(cursor.fetchall())