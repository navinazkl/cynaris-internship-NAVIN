import sqlite3
import pandas as pd

conn = sqlite3.connect(":memory:")
cursor = conn.cursor()


cursor.execute("""
CREATE TABLE sales (
id       INTEGER PRIMARY KEY,
product  TEXT,
region   TEXT,
amount   DECIMAL(10,2),
sale_date DATE,
quantity INTEGER,
discount DECIMAL(4,2)
)
""")


cursor.executemany(
    "INSERT INTO sales VALUES (?,?,?,?,?,?,?)",
    [
        (1, "Laptop", "North", 85000, "2026-01-15", 2, 0.05),
        (2, "Phone", "South", 45000, "2026-02-20", 5, 0.10),
        (3, "Tablet", "East", 32000, "2026-01-28", 3, 0.00),
        (4, "Laptop", "West", 85000, "2026-03-10", 1, 0.15),
        (5, "Phone", "North", 45000, "2026-02-05", 4, 0.05),
        (6, "Headphones", "South", 8000, "2026-03-15", 10, 0.00),
        (7, "Tablet", "North", 32000, "2026-04-01", 2, 0.08),
        (8, "Laptop", "East", 85000, "2026-01-20", 3, 0.10),
        (9, "Phone", "West", 45000, "2026-04-18", 6, 0.00),
        (10, "Headphones", "East", 8000, "2026-02-28", 8, 0.05),
        (11, "Tablet", "South", 32000, "2026-03-22", 1, 0.12),
        (12, "Laptop", "South", 85000, "2026-05-10", 2, None),
    ],
)
conn.commit()

north_sales = pd.read_sql("SELECT * FROM sales WHERE region = 'North'", conn)
print(north_sales)

result = pd.read_sql("SELECT product, amount FROM sales WHERE amount >= 45000", conn)
print(result)

result = pd.read_sql(
    "SELECT * FROM sales WHERE region = 'South' AND quantity >= 5", conn
)
print(result)

result = pd.read_sql(
    "SELECT * FROM sales WHERE region = 'East' OR region = 'West'", conn
)
print(result)

result = pd.read_sql("SELECT * FROM sales WHERE NOT (region = 'South')", conn)
print(result)

result = pd.read_sql("SELECT * FROM sales WHERE product LIKE 'P%'", conn)
print(result)

result = pd.read_sql("SELECT * FROM sales WHERE product IN ('Laptop', 'Tablet')", conn)
print(result)

result = pd.read_sql(
    "SELECT * FROM sales WHERE sale_date BETWEEN '2026-02-01' AND '2026-03-31'", conn
)
print(result)

result = pd.read_sql("SELECT * FROM sales WHERE discount IS NULL", conn)
print(result)

result = pd.read_sql("SELECT * FROM sales WHERE discount = 0", conn)
print(result)

north_sales.to_csv("north_sales.csv", index=False)
conn.close()
