import sqlite3

connection = sqlite3.connect("bookstore.db")
cursor = connection.cursor()

cursor.execute("DROP TABLE IF EXISTS books")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    price REAL NOT NULL
)
""")

cursor.execute(
    "INSERT INTO books (title, author, price) VALUES (?, ?, ?)",
    ("Think Python", "Allen B. Downey", 475.00)
)

connection.commit()
connection.close()

print("Database created and book data inserted successfully")
