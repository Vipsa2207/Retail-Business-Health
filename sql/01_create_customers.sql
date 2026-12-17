CREATE TABLE customers AS
SELECT customer_id,
       MAX(country)              AS country,
       MIN(invoice_date)         AS first_purchase,
       COUNT(DISTINCT invoice)   AS total_orders
FROM transactions
WHERE customer_id IS NOT NULL
GROUP BY customer_id;

SELECT COUNT(*) FROM customers;