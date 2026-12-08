CREATE TABLE customers(
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL
);
CREATE TABLE orders(
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id)
);

INSERT INTO customers (customer_id, customer_name) VALUES
(1, 'Alice'),
(2, 'Bob'),
(3, 'Charlie');

INSERT INTO orders (order_id, customer_id) VALUES
(101, 1),
(102, 2),
(103, 3)
(104,NULL); 

SELECT c.customer_name,o.order_id
FROM customers AS c
INNER JOIN orders AS o
ON c.customer_id = o.customer_id;