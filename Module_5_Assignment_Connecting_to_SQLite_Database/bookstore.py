import sqlite3

title = input("Enter book title: ")
quantity = int(input("Enter number of copies: "))

connection = sqlite3.connect("bookstore.db")
cursor = connection.cursor()

cursor.execute(
    "SELECT price FROM books WHERE title = ?",
    (title,)
)

result = cursor.fetchone()

if result is None:
    print("Book not found.")
else:
    price = result[0]
    total = price * quantity

    print(f"Price per copy: Rs. {price:.2f}")
    print(f"Total amount: Rs. {total:.2f}")

connection.close()