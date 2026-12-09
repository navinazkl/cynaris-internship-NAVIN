CREATE TABLE retail_sales (
    sale_id INTEGER PRIMARY KEY,
    sale_date TEXT NOT NULL,
    region TEXT NOT NULL,
    category TEXT NOT NULL,
    sale_amount INTEGER NOT NULL
);

INSERT INTO retail_sales (sale_id, sale_date, region, category, sale_amount) VALUES
    (1, '2026-01-05', 'North', 'Electronics', 1200),
    (2, '2026-01-10', 'North', 'Electronics', 800),
    (3, '2026-01-15', 'South', 'Electronics', 1500),
    (4, '2026-01-22', 'North', 'Furniture', 600),
    (5, '2026-02-04', 'South', 'Furniture', 900),
    (6, '2026-02-11', 'North', 'Electronics', 1100),
    (7, '2026-02-17', 'South', 'Electronics', 700),
    (8, '2026-02-25', 'North', 'Furniture', 500);

SELECT COUNT(*) AS sale_count
FROM retail_sales;

SELECT SUM(sale_amount) AS total_sales
FROM retail_sales;

SELECT AVG(sale_amount) AS average_sale
FROM retail_sales;

SELECT MAX(sale_amount) AS highest_sale
FROM retail_sales;

SELECT MIN(sale_amount) AS lowest_sale
FROM retail_sales;

SELECT strftime('%Y-%m', sale_date) AS sale_month,
       SUM(sale_amount) AS monthly_sales
FROM retail_sales
GROUP BY strftime('%Y-%m', sale_date)
ORDER BY sale_month;

SELECT region,
       category,
       strftime('%Y-%m', sale_date) AS sale_month,
       COUNT(*) AS sale_count,
       SUM(sale_amount) AS total_sales
FROM retail_sales
GROUP BY region, category, strftime('%Y-%m', sale_date)
ORDER BY region, category, sale_month;

SELECT region, SUM(sale_amount) AS total_sales
FROM retail_sales
GROUP BY region
HAVING SUM(sale_amount) > 3500;

SELECT sale_id,
       sale_date,
       sale_amount,
       SUM(sale_amount) OVER (
           ORDER BY sale_date, sale_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM retail_sales
ORDER BY sale_date, sale_id;