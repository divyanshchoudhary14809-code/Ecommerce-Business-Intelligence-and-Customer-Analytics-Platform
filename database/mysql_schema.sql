CREATE DATABASE IF NOT EXISTS ecommerce;
USE ecommerce;

CREATE TABLE IF NOT EXISTS customers (
 customer_id CHAR(32) PRIMARY KEY, customer_unique_id CHAR(32),
 customer_zip_code_prefix INT, customer_city VARCHAR(100), customer_state CHAR(2)
);
CREATE TABLE IF NOT EXISTS sellers (
 seller_id CHAR(32) PRIMARY KEY, seller_zip_code_prefix INT,
 seller_city VARCHAR(100), seller_state CHAR(2)
);
CREATE TABLE IF NOT EXISTS products (
 product_id CHAR(32) PRIMARY KEY, product_category_name VARCHAR(100),
 product_name_lenght INT, product_description_lenght INT, product_photos_qty INT,
 product_weight_g INT, product_length_cm INT, product_height_cm INT, product_width_cm INT
);
CREATE TABLE IF NOT EXISTS orders (
 order_id CHAR(32) PRIMARY KEY, customer_id CHAR(32), order_status VARCHAR(24),
 order_purchase_timestamp DATETIME, order_approved_at DATETIME,
 order_delivered_carrier_date DATETIME, order_delivered_customer_date DATETIME,
 order_estimated_delivery_date DATETIME,
 FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE IF NOT EXISTS order_items (
 order_id CHAR(32), order_item_id INT, product_id CHAR(32), seller_id CHAR(32),
 shipping_limit_date DATETIME, price DECIMAL(12,2), freight_value DECIMAL(12,2),
 PRIMARY KEY(order_id,order_item_id),
 FOREIGN KEY(order_id) REFERENCES orders(order_id),
 FOREIGN KEY(product_id) REFERENCES products(product_id),
 FOREIGN KEY(seller_id) REFERENCES sellers(seller_id)
);
CREATE TABLE IF NOT EXISTS order_payments (
 order_id CHAR(32), payment_sequential INT, payment_type VARCHAR(32),
 payment_installments INT, payment_value DECIMAL(12,2),
 PRIMARY KEY(order_id,payment_sequential),
 FOREIGN KEY(order_id) REFERENCES orders(order_id)
);
CREATE TABLE IF NOT EXISTS order_reviews (
 review_id CHAR(32) PRIMARY KEY, order_id CHAR(32), review_score TINYINT,
 review_comment_title TEXT, review_comment_message TEXT,
 review_creation_date DATETIME, review_answer_timestamp DATETIME,
 FOREIGN KEY(order_id) REFERENCES orders(order_id)
);
