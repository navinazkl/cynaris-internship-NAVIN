CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id)
);

INSERT INTO customers (customer_id, customer_name) VALUES
    (1, 'Alice'),
    (2, 'Bob'),
    (3, 'Charlie'),
    (4, 'Dana')
ON CONFLICT (customer_id) DO NOTHING;

INSERT INTO orders (order_id, customer_id) VALUES
    (101, 1),
    (102, 2),
    (103, 3),
    (104, NULL),
    (105, 1)
ON CONFLICT (order_id) DO NOTHING;

SELECT c.customer_name, o.order_id
FROM customers AS c
INNER JOIN orders AS o
    ON c.customer_id = o.customer_id;

SELECT c.customer_name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id;

SELECT c.customer_name, o.order_id
FROM customers AS c
RIGHT JOIN orders AS o
    ON c.customer_id = o.customer_id;

SELECT c.customer_name, o.order_id
FROM customers AS c
FULL OUTER JOIN orders AS o
    ON c.customer_id = o.customer_id;

SELECT c.customer_name, COUNT(o.order_id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_name;

SELECT o1.customer_id,
       o1.order_id AS first_order_id,
       o2.order_id AS second_order_id
FROM orders AS o1
INNER JOIN orders AS o2
    ON o1.customer_id = o2.customer_id
   AND o1.order_id < o2.order_id;