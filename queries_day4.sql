CREATE TABLE retail_sales_day4 (
    sale_id INTEGER PRIMARY KEY,
    region TEXT NOT NULL,
    salesperson TEXT NOT NULL,
    sale_amount INTEGER NOT NULL
);

INSERT INTO retail_sales_day4 (sale_id, region, salesperson, sale_amount) VALUES
    (1, 'North', 'Anu', 1200),
    (2, 'North', 'Ravi', 800),
    (3, 'South', 'Meera', 1500),
    (4, 'North', 'Anu', 600),
    (5, 'South', 'Dev', 900),
    (6, 'North', 'Ravi', 1100),
    (7, 'South', 'Meera', 700),
    (8, 'North', 'Anu', 500);

SELECT sale_id, region, salesperson, sale_amount
FROM retail_sales_day4
WHERE sale_amount > (
    SELECT AVG(sale_amount)
    FROM retail_sales_day4
)
ORDER BY sale_id;

SELECT t.region, t.salesperson, t.total_sales
FROM (
    SELECT region, salesperson, SUM(sale_amount) AS total_sales
    FROM retail_sales_day4
    GROUP BY region, salesperson
) AS t
WHERE t.total_sales = (
    SELECT SUM(s.sale_amount)
    FROM retail_sales_day4 AS s
    WHERE s.region = t.region
    GROUP BY s.salesperson
    ORDER BY SUM(s.sale_amount) DESC
    LIMIT 1
)
ORDER BY t.region, t.salesperson;

WITH sales_average AS (
    SELECT AVG(sale_amount) AS average_sale
    FROM retail_sales_day4
)
SELECT s.sale_id, s.region, s.salesperson, s.sale_amount
FROM retail_sales_day4 AS s
CROSS JOIN sales_average AS a
WHERE s.sale_amount > a.average_sale
ORDER BY s.sale_id;

WITH regional_totals AS (
    SELECT region, SUM(sale_amount) AS total_sales
    FROM retail_sales_day4
    GROUP BY region
),
regional_benchmark AS (
    SELECT AVG(total_sales) AS average_regional_total
    FROM regional_totals
)
SELECT r.region, r.total_sales, b.average_regional_total
FROM regional_totals AS r
CROSS JOIN regional_benchmark AS b
WHERE r.total_sales > b.average_regional_total
ORDER BY r.region;