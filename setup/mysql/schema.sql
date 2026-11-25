-- Schema MySQL 8.0.
-- Copied from the ERD diagram.

DROP DATABASE IF EXISTS ecommerce;
CREATE DATABASE ecommerce;
USE ecommerce;

CREATE TABLE users (
  user_id        INT UNSIGNED PRIMARY KEY,
  name           VARCHAR(100) NOT NULL,
  email          VARCHAR(255) NOT NULL UNIQUE,
  password_hash  VARCHAR(255) NOT NULL,
  created_at     DATETIME     NOT NULL
);

CREATE TABLE addresses (
  address_id   INT UNSIGNED PRIMARY KEY,
  user_id      INT UNSIGNED NOT NULL,
  line1        VARCHAR(120) NOT NULL,
  city         VARCHAR(80)  NOT NULL,
  state        VARCHAR(50)  NOT NULL,
  postal_code  VARCHAR(20)  NOT NULL,
  country      CHAR(2)      NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE categories (
  category_id    SMALLINT UNSIGNED PRIMARY KEY,
  category_name  VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE products (
  product_id          INT UNSIGNED PRIMARY KEY,
  category_id         SMALLINT UNSIGNED NOT NULL,
  name                VARCHAR(150)  NOT NULL,
  base_price          DECIMAL(10,2) NOT NULL,
  restocking_fee_pct  DECIMAL(5,2)  NOT NULL DEFAULT 0,
  FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE product_variants (
  variant_id      INT UNSIGNED PRIMARY KEY,
  product_id      INT UNSIGNED NOT NULL,
  sku             VARCHAR(40)  NOT NULL UNIQUE,
  size            VARCHAR(10)  NULL,
  color           VARCHAR(30)  NULL,
  stock_quantity  INT UNSIGNED NOT NULL,
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE carts (
  cart_id      INT UNSIGNED PRIMARY KEY,
  user_id      INT UNSIGNED NOT NULL,
  status       ENUM('active','converted','abandoned') NOT NULL,
  last_device  ENUM('laptop','tablet','phone')        NOT NULL,
  created_at   DATETIME NOT NULL,
  updated_at   DATETIME NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE cart_items (
  cart_item_id  INT UNSIGNED PRIMARY KEY,
  cart_id       INT UNSIGNED NOT NULL,
  variant_id    INT UNSIGNED NOT NULL,
  quantity      SMALLINT UNSIGNED NOT NULL,
  UNIQUE (cart_id, variant_id),
  FOREIGN KEY (cart_id)    REFERENCES carts(cart_id),
  FOREIGN KEY (variant_id) REFERENCES product_variants(variant_id)
);

CREATE TABLE orders (
  order_id      INT UNSIGNED PRIMARY KEY,
  user_id       INT UNSIGNED NOT NULL,
  cart_id       INT UNSIGNED NOT NULL UNIQUE,
  order_date    DATETIME NOT NULL,
  status        ENUM('placed','shipped','delivered','cancelled') NOT NULL,
  tax_amount    DECIMAL(10,2) NOT NULL,
  shipping_fee  DECIMAL(8,2)  NOT NULL,
  total_amount  DECIMAL(10,2) NOT NULL,   -- desnormalizado (ver Parte 1, item 5)
  FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (cart_id) REFERENCES carts(cart_id)
);

CREATE TABLE order_items (
  order_item_id  INT UNSIGNED PRIMARY KEY,
  order_id       INT UNSIGNED NOT NULL,
  variant_id     INT UNSIGNED NOT NULL,
  quantity       SMALLINT UNSIGNED NOT NULL,
  unit_price     DECIMAL(10,2) NOT NULL,
  FOREIGN KEY (order_id)   REFERENCES orders(order_id),
  FOREIGN KEY (variant_id) REFERENCES product_variants(variant_id)
);

CREATE TABLE payments (
  payment_id      INT UNSIGNED PRIMARY KEY,
  order_id        INT UNSIGNED NOT NULL,
  payment_method  ENUM('credit_card','bank_account') NOT NULL,
  provider_token  VARCHAR(64)   NOT NULL,
  amount          DECIMAL(10,2) NOT NULL,
  status          ENUM('approved','declined','refunded') NOT NULL,
  created_at      DATETIME NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE shipping_options (
  shipping_option_id  TINYINT UNSIGNED PRIMARY KEY,
  name                VARCHAR(40)  NOT NULL,
  fee                 DECIMAL(8,2) NOT NULL,
  estimated_days      TINYINT UNSIGNED NOT NULL
);

CREATE TABLE shipments (
  shipment_id             INT UNSIGNED PRIMARY KEY,
  order_id                INT UNSIGNED NOT NULL,
  shipping_option_id      TINYINT UNSIGNED NOT NULL,
  address_id              INT UNSIGNED NOT NULL,
  tracking_number         VARCHAR(40) NULL,
  status                  ENUM('pending','shipped','in_transit','delivered') NOT NULL,
  expected_ship_date      DATE NOT NULL,
  expected_delivery_date  DATE NOT NULL,
  FOREIGN KEY (order_id)           REFERENCES orders(order_id),
  FOREIGN KEY (shipping_option_id) REFERENCES shipping_options(shipping_option_id),
  FOREIGN KEY (address_id)         REFERENCES addresses(address_id)
);

CREATE TABLE returns (
  return_id            INT UNSIGNED PRIMARY KEY,
  order_item_id        INT UNSIGNED NOT NULL,
  quantity             SMALLINT UNSIGNED NOT NULL,
  return_type          ENUM('refund','exchange') NOT NULL,
  status               ENUM('requested','in_transit','received','completed','rejected') NOT NULL,
  refund_amount        DECIMAL(10,2) NULL,
  restocking_fee       DECIMAL(10,2) NULL,
  exchange_variant_id  INT UNSIGNED NULL,
  requested_at         DATETIME NOT NULL,
  FOREIGN KEY (order_item_id)       REFERENCES order_items(order_item_id),
  FOREIGN KEY (exchange_variant_id) REFERENCES product_variants(variant_id)
);

-- MySQL auto-indexes the foreign keys (user_id, product_id, variant_id...).
CREATE INDEX idx_orders_order_date ON orders(order_date);