-- ============================================================================
-- RushMore Pizzeria Database Schema
-- Database: rushmore_db
-- Description: Production-ready PostgreSQL schema for pizza delivery system
-- Author: Database Engineering Team
-- Date: February 2026
-- ============================================================================

-- Drop tables if they exist (for clean re-runs)
DROP TABLE IF EXISTS Order_Items CASCADE;
DROP TABLE IF EXISTS Orders CASCADE;
DROP TABLE IF EXISTS Recipe_Ingredients CASCADE;
DROP TABLE IF EXISTS Menu_Items CASCADE;
DROP TABLE IF EXISTS Ingredients CASCADE;
DROP TABLE IF EXISTS Customers CASCADE;
DROP TABLE IF EXISTS Stores CASCADE;

-- ============================================================================
-- TABLE: Stores
-- Description: Physical pizzeria locations
-- ============================================================================
CREATE TABLE Stores (
    store_id SERIAL PRIMARY KEY,
    address VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_phone_format CHECK (phone_number ~ '^[0-9\-\+\(\) ]+$')
);

-- Index for location-based queries
CREATE INDEX idx_stores_city ON Stores(city);

-- ============================================================================
-- TABLE: Customers
-- Description: Customer PII (Personally Identifiable Information)
-- ============================================================================
CREATE TABLE Customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    CONSTRAINT chk_customer_phone CHECK (phone_number ~ '^[0-9\-\+\(\) ]+$')
);

-- Indexes for common customer lookups
CREATE INDEX idx_customers_email ON Customers(email);
CREATE INDEX idx_customers_phone ON Customers(phone_number);
CREATE INDEX idx_customers_last_name ON Customers(last_name);

-- ============================================================================
-- TABLE: Ingredients
-- Description: Master list of raw ingredients for inventory tracking
-- ============================================================================
CREATE TABLE Ingredients (
    ingredient_id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    stock_quantity NUMERIC(10, 2) NOT NULL DEFAULT 0,
    unit VARCHAR(20) NOT NULL,
    CONSTRAINT chk_stock_positive CHECK (stock_quantity >= 0),
    CONSTRAINT chk_unit_valid CHECK (unit IN ('kg', 'g', 'liters', 'ml', 'units', 'pieces'))
);

-- Index for ingredient name searches
CREATE INDEX idx_ingredients_name ON Ingredients(name);

-- ============================================================================
-- TABLE: Menu_Items
-- Description: Master product catalog (pizzas, drinks, sides)
-- ============================================================================
CREATE TABLE Menu_Items (
    item_id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL,
    size VARCHAR(20),
    price NUMERIC(10, 2) NOT NULL,
    CONSTRAINT chk_category_valid CHECK (category IN ('Pizza', 'Drink', 'Side', 'Dessert')),
    CONSTRAINT chk_price_positive CHECK (price > 0),
    CONSTRAINT chk_size_valid CHECK (size IN ('Small', 'Medium', 'Large', '500ml', '1L', '2L', 'N/A', NULL))
);

-- Indexes for menu browsing
CREATE INDEX idx_menu_category ON Menu_Items(category);
CREATE INDEX idx_menu_name ON Menu_Items(name);

-- ============================================================================
-- TABLE: Recipe_Ingredients
-- Description: Junction table linking menu items to their ingredient recipes
-- This enables tracking what ingredients are needed for each menu item
-- ============================================================================
CREATE TABLE Recipe_Ingredients (
    recipe_id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL REFERENCES Menu_Items(item_id) ON DELETE CASCADE,
    ingredient_id INTEGER NOT NULL REFERENCES Ingredients(ingredient_id) ON DELETE RESTRICT,
    quantity_needed NUMERIC(10, 2) NOT NULL,
    CONSTRAINT chk_quantity_positive CHECK (quantity_needed > 0),
    CONSTRAINT unique_recipe_item_ingredient UNIQUE(item_id, ingredient_id)
);

-- Indexes for recipe lookups
CREATE INDEX idx_recipe_item ON Recipe_Ingredients(item_id);
CREATE INDEX idx_recipe_ingredient ON Recipe_Ingredients(ingredient_id);

-- ============================================================================
-- TABLE: Orders
-- Description: Master transaction table - one row per customer order
-- ============================================================================
CREATE TABLE Orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES Customers(customer_id) ON DELETE SET NULL,
    store_id INTEGER NOT NULL REFERENCES Stores(store_id) ON DELETE RESTRICT,
    order_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount NUMERIC(10, 2) NOT NULL,
    CONSTRAINT chk_total_positive CHECK (total_amount >= 0)
);

-- Indexes for analytics and reporting
CREATE INDEX idx_orders_customer ON Orders(customer_id);
CREATE INDEX idx_orders_store ON Orders(store_id);
CREATE INDEX idx_orders_timestamp ON Orders(order_timestamp);
CREATE INDEX idx_orders_date ON Orders(DATE(order_timestamp));

-- ============================================================================
-- TABLE: Order_Items
-- Description: Line items for each order (what was actually purchased)
-- ============================================================================
CREATE TABLE Order_Items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES Orders(order_id) ON DELETE CASCADE,
    item_id INTEGER NOT NULL REFERENCES Menu_Items(item_id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price NUMERIC(10, 2) NOT NULL,
    subtotal NUMERIC(10, 2) NOT NULL,
    CONSTRAINT chk_quantity_positive_order CHECK (quantity > 0),
    CONSTRAINT chk_unit_price_positive CHECK (unit_price > 0),
    CONSTRAINT chk_subtotal_positive CHECK (subtotal >= 0)
);

-- Indexes for order detail queries
CREATE INDEX idx_order_items_order ON Order_Items(order_id);
CREATE INDEX idx_order_items_item ON Order_Items(item_id);

-- ============================================================================
-- VIEWS FOR ANALYTICS
-- ============================================================================

-- View: Daily Sales Summary
CREATE OR REPLACE VIEW daily_sales_summary AS
SELECT 
    DATE(order_timestamp) as sale_date,
    store_id,
    COUNT(order_id) as total_orders,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as avg_order_value
FROM Orders
GROUP BY DATE(order_timestamp), store_id
ORDER BY sale_date DESC, store_id;

-- View: Popular Menu Items
CREATE OR REPLACE VIEW popular_menu_items AS
SELECT 
    mi.item_id,
    mi.name,
    mi.category,
    COUNT(oi.order_item_id) as times_ordered,
    SUM(oi.quantity) as total_quantity_sold,
    SUM(oi.subtotal) as total_revenue
FROM Menu_Items mi
LEFT JOIN Order_Items oi ON mi.item_id = oi.item_id
GROUP BY mi.item_id, mi.name, mi.category
ORDER BY total_quantity_sold DESC;

-- View: Customer Lifetime Value
CREATE OR REPLACE VIEW customer_lifetime_value AS
SELECT 
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email,
    COUNT(o.order_id) as total_orders,
    COALESCE(SUM(o.total_amount), 0) as lifetime_value,
    COALESCE(AVG(o.total_amount), 0) as avg_order_value,
    MAX(o.order_timestamp) as last_order_date
FROM Customers c
LEFT JOIN Orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.first_name, c.last_name, c.email
ORDER BY lifetime_value DESC;

-- ============================================================================
-- COMMENTS FOR DOCUMENTATION
-- ============================================================================
COMMENT ON TABLE Stores IS 'Physical pizzeria locations with contact information';
COMMENT ON TABLE Customers IS 'Customer PII - protected sensitive data';
COMMENT ON TABLE Ingredients IS 'Raw ingredients inventory tracking';
COMMENT ON TABLE Menu_Items IS 'Product catalog for all sellable items';
COMMENT ON TABLE Recipe_Ingredients IS 'Recipe definitions - which ingredients make which menu items';
COMMENT ON TABLE Orders IS 'Master transaction table - complete customer orders';
COMMENT ON TABLE Order_Items IS 'Order line items - individual products within orders';

-- ============================================================================
-- SAMPLE DATA VERIFICATION QUERIES
-- ============================================================================

-- These queries can be run after data population to verify the database
/*
-- Check row counts
SELECT 'Stores' as table_name, COUNT(*) as row_count FROM Stores
UNION ALL
SELECT 'Customers', COUNT(*) FROM Customers
UNION ALL
SELECT 'Ingredients', COUNT(*) FROM Ingredients
UNION ALL
SELECT 'Menu_Items', COUNT(*) FROM Menu_Items
UNION ALL
SELECT 'Recipe_Ingredients', COUNT(*) FROM Recipe_Ingredients
UNION ALL
SELECT 'Orders', COUNT(*) FROM Orders
UNION ALL
SELECT 'Order_Items', COUNT(*) FROM Order_Items;

-- Verify referential integrity
SELECT 
    'Orders with NULL customer' as check_name,
    COUNT(*) as count 
FROM Orders 
WHERE customer_id IS NULL;

-- Check for orphaned records (should be 0)
SELECT 
    'Order_Items without valid Order' as check_name,
    COUNT(*) as count 
FROM Order_Items oi 
LEFT JOIN Orders o ON oi.order_id = o.order_id 
WHERE o.order_id IS NULL;
*/
