"""
RushMore Pizzeria Database Population Script
============================================
This script generates realistic fake data for the RushMore Pizzeria database
using the Faker library. It connects to a cloud PostgreSQL instance and
populates all tables with test data while respecting foreign key constraints.

Requirements:
- psycopg2-binary
- faker
- python-dotenv
"""

import os
import random
from datetime import datetime, timedelta
from decimal import Decimal
from faker import Faker
import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Faker
fake = Faker()

# Database configuration from environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_NAME', 'rushmore-schema'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'port': os.getenv('DB_PORT', '5432')
}

# Target data volumes
TARGET_STORES = 5
TARGET_CUSTOMERS = 2000
TARGET_INGREDIENTS = 50
TARGET_MENU_ITEMS = 30
TARGET_ORDERS = 8000

# Pizza-specific data
PIZZA_TOPPINGS = [
    'Pepperoni', 'Italian Sausage', 'Ham', 'Bacon', 'Ground Beef',
    'Chicken', 'Anchovies', 'Mushrooms', 'Bell Peppers', 'Onions',
    'Black Olives', 'Green Olives', 'Tomatoes', 'Spinach', 'Jalapeños',
    'Pineapple', 'Banana Peppers', 'Sun-dried Tomatoes', 'Artichoke Hearts',
    'Basil', 'Arugula', 'Garlic', 'Feta Cheese', 'Goat Cheese', 
    'Parmesan Cheese', 'Cheddar Cheese'
]

BASE_INGREDIENTS = [
    ('Pizza Dough', 'kg', 100.0),
    ('Tomato Sauce', 'liters', 50.0),
    ('Mozzarella Cheese', 'kg', 80.0),
    ('Olive Oil', 'liters', 20.0),
    ('Salt', 'kg', 5.0),
    ('Black Pepper', 'kg', 2.0),
    ('Oregano', 'kg', 1.5),
    ('Basil', 'kg', 3.0),
    ('Garlic Powder', 'kg', 2.0),
]

DRINK_SIZES = ['500ml', '1L', '2L']
DRINKS = ['Coca-Cola', 'Pepsi', 'Sprite', '7-Up', 'Fanta Orange', 
          'Root Beer', 'Lemonade', 'Iced Tea', 'Water']

SIDES = ['Garlic Bread', 'Breadsticks', 'Buffalo Wings', 'BBQ Wings',
         'Mozzarella Sticks', 'Onion Rings', 'French Fries', 'Caesar Salad',
         'Garden Salad', 'Coleslaw']

DESSERTS = ['Chocolate Brownie', 'Tiramisu', 'Cheesecake', 'Apple Pie',
            'Cinnamon Sticks', 'Ice Cream']

PIZZA_TYPES = [
    'Margherita', 'Pepperoni', 'Hawaiian', 'Meat Lovers', 'Veggie Supreme',
    'BBQ Chicken', 'Buffalo Chicken', 'Supreme', 'Four Cheese', 'White Pizza',
    'Mexican', 'Greek', 'Seafood', 'Pesto Chicken'
]

CITIES = [
    'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix',
    'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'Austin'
]


def get_connection():
    """Establish database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print(f"✓ Connected to database: {DB_CONFIG['database']} at {DB_CONFIG['host']}")
        return conn
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        raise


def populate_stores(conn):
    """Populate Stores table"""
    print("\n📍 Populating Stores...")
    cursor = conn.cursor()
    
    stores = []
    for i in range(TARGET_STORES):
        city = random.choice(CITIES)
        store = {
            'address': fake.street_address(),
            'city': city,
            'phone_number': fake.numerify('###-###-####'),
            'opened_at': fake.date_time_between(start_date='-5y', end_date='-1y')
        }
        stores.append(store)
    
    insert_query = """
        INSERT INTO Stores (address, city, phone_number, opened_at)
        VALUES (%(address)s, %(city)s, %(phone_number)s, %(opened_at)s)
        RETURNING store_id
    """
    
    store_ids = []
    for store in stores:
        cursor.execute(insert_query, store)
        store_id = cursor.fetchone()[0]
        store_ids.append(store_id)
    
    conn.commit()
    cursor.execute("SELECT store_id FROM Stores")
    all_store_ids = [row[0] for row in cursor.fetchall()]
    print(f"  ✓ Inserted {len(store_ids)} stores ({len(all_store_ids)} total in DB)")
    return all_store_ids


def populate_customers(conn):
    """Populate Customers table"""
    print("\n👥 Populating Customers...")
    cursor = conn.cursor()
    
    customers = []
    for i in range(TARGET_CUSTOMERS):
        first_name = fake.first_name()
        last_name = fake.last_name()
        customer = {
            'first_name': first_name,
            'last_name': last_name,
            'email': fake.email(),
            'phone_number': fake.numerify('###-###-####'),
            'created_at': fake.date_time_between(start_date='-2y', end_date='now')
        }
        customers.append(customer)
    
    insert_query = """
        INSERT INTO Customers (first_name, last_name, email, phone_number, created_at)
        VALUES (%(first_name)s, %(last_name)s, %(email)s, %(phone_number)s, %(created_at)s)
        RETURNING customer_id
    """
    
    customer_ids = []
    batch_size = 500
    for i in range(0, len(customers), batch_size):
        batch = customers[i:i+batch_size]
        for customer in batch:
            try:
                cursor.execute(insert_query, customer)
                customer_id = cursor.fetchone()[0]
                customer_ids.append(customer_id)
            except psycopg2.IntegrityError:
                # Skip duplicates (email or phone conflict)
                conn.rollback()
                continue
        conn.commit()
        print(f"  Progress: {min(i+batch_size, len(customers))}/{len(customers)}", end='\r')
    
    # Re-query all valid customer IDs from DB to avoid FK violations
    # from any pre-existing rows inserted in prior runs
    cursor.execute("SELECT customer_id FROM Customers")
    all_customer_ids = [row[0] for row in cursor.fetchall()]
    print(f"\n  ✓ Inserted {len(customer_ids)} customers ({len(all_customer_ids)} total in DB)")
    return all_customer_ids


def populate_ingredients(conn):
    """Populate Ingredients table"""
    print("\n🥬 Populating Ingredients...")
    cursor = conn.cursor()
    
    ingredients = []
    
    # Add base ingredients
    for name, unit, stock in BASE_INGREDIENTS:
        ingredients.append({
            'name': name,
            'stock_quantity': stock,
            'unit': unit
        })
    
    # Add pizza toppings
    for topping in PIZZA_TOPPINGS:
        ingredients.append({
            'name': topping,
            'stock_quantity': round(random.uniform(10, 50), 2),
            'unit': 'kg'
        })
    
    # Add other ingredients
    other_ingredients = [
        ('Buffalo Sauce', 'liters', 15.0),
        ('BBQ Sauce', 'liters', 15.0),
        ('Ranch Dressing', 'liters', 10.0),
        ('Blue Cheese Dressing', 'liters', 8.0),
        ('Chicken Breast', 'kg', 40.0),
        ('Shrimp', 'kg', 20.0),
        ('Clams', 'kg', 15.0),
        ('Bread Dough', 'kg', 30.0),
        ('Butter', 'kg', 25.0),
        ('Cinnamon', 'kg', 2.0),
        ('Sugar', 'kg', 20.0),
        ('Chocolate', 'kg', 15.0),
        ('Cream Cheese', 'kg', 10.0),
        ('Apples', 'kg', 20.0),
    ]
    
    for name, unit, stock in other_ingredients:
        if len(ingredients) < TARGET_INGREDIENTS:
            ingredients.append({
                'name': name,
                'stock_quantity': stock,
                'unit': unit
            })
    
    insert_query = """
        INSERT INTO Ingredients (name, stock_quantity, unit)
        VALUES (%(name)s, %(stock_quantity)s, %(unit)s)
        ON CONFLICT (name) DO NOTHING
        RETURNING ingredient_id
    """

    fetch_query = "SELECT ingredient_id FROM Ingredients WHERE name = %(name)s"

    ingredient_ids = []
    for ingredient in ingredients:
        cursor.execute(insert_query, ingredient)
        row = cursor.fetchone()
        if row:
            ingredient_ids.append(row[0])
        else:
            # Duplicate — fetch existing row's ID
            cursor.execute(fetch_query, ingredient)
            ingredient_ids.append(cursor.fetchone()[0])

    conn.commit()
    print(f"  ✓ Inserted {len(ingredient_ids)} ingredients")
    return ingredient_ids


def populate_menu_items(conn, ingredient_ids):
    """Populate Menu_Items and Recipe_Ingredients tables"""
    print("\n🍕 Populating Menu Items and Recipes...")
    cursor = conn.cursor()
    
    menu_items = []
    
    # Pizzas
    sizes = ['Small', 'Medium', 'Large']
    pizza_prices = {'Small': 9.99, 'Medium': 12.99, 'Large': 15.99}
    
    for pizza_type in PIZZA_TYPES[:14]:  # Limit to fit target
        for size in sizes:
            menu_items.append({
                'name': f'{size} {pizza_type} Pizza',
                'category': 'Pizza',
                'size': size,
                'price': Decimal(str(pizza_prices[size]))
            })
    
    # Drinks
    drink_prices = {'500ml': 1.99, '1L': 2.99, '2L': 3.99}
    for drink in DRINKS[:5]:  # Limit drinks
        for size in DRINK_SIZES:
            menu_items.append({
                'name': f'{drink} {size}',
                'category': 'Drink',
                'size': size,
                'price': Decimal(str(drink_prices[size]))
            })
    
    # Sides
    for side in SIDES[:8]:  # Limit sides
        menu_items.append({
            'name': side,
            'category': 'Side',
            'size': 'N/A',
            'price': Decimal(str(round(random.uniform(4.99, 8.99), 2)))
        })
    
    # Desserts
    for dessert in DESSERTS[:6]:
        menu_items.append({
            'name': dessert,
            'category': 'Dessert',
            'size': 'N/A',
            'price': Decimal(str(round(random.uniform(3.99, 6.99), 2)))
        })
    
    # Limit to target
    menu_items = menu_items[:TARGET_MENU_ITEMS]
    
    insert_query = """
        INSERT INTO Menu_Items (name, category, size, price)
        VALUES (%(name)s, %(category)s, %(size)s, %(price)s)
        RETURNING item_id
    """
    
    item_ids = []
    for item in menu_items:
        cursor.execute(insert_query, item)
        item_id = cursor.fetchone()[0]
        item_ids.append((item_id, item['category']))
    
    conn.commit()
    
    # Create recipes for pizzas
    print("  Creating recipes...")
    recipe_query = """
        INSERT INTO Recipe_Ingredients (item_id, ingredient_id, quantity_needed)
        VALUES (%s, %s, %s)
    """
    
    for item_id, category in item_ids:
        if category == 'Pizza':
            # Every pizza needs dough, sauce, cheese
            base_recipes = [
                (item_id, ingredient_ids[0], 0.3),  # Dough
                (item_id, ingredient_ids[1], 0.15), # Tomato Sauce
                (item_id, ingredient_ids[2], 0.2),  # Mozzarella
            ]
            # Add random toppings
            num_toppings = random.randint(2, 5)
            topping_ingredients = random.sample(ingredient_ids[9:35], num_toppings)
            for ing_id in topping_ingredients:
                base_recipes.append((item_id, ing_id, round(random.uniform(0.05, 0.15), 2)))
            
            cursor.executemany(recipe_query, base_recipes)
    
    conn.commit()
    cursor.execute("SELECT item_id FROM Menu_Items")
    all_item_ids = [row[0] for row in cursor.fetchall()]
    print(f"  ✓ Inserted {len(item_ids)} menu items with recipes ({len(all_item_ids)} total in DB)")
    return all_item_ids


def populate_orders(conn, customer_ids, store_ids, item_ids):
    """Populate Orders and Order_Items tables"""
    print("\n📦 Populating Orders...")
    cursor = conn.cursor()
    
    order_ids = []
    order_items_data = []
    
    # Generate orders over the past year
    start_date = datetime.now() - timedelta(days=365)
    
    for i in range(TARGET_ORDERS):
        customer_id = random.choice(customer_ids)
        store_id = random.choice(store_ids)
        
        # Random timestamp in the past year
        days_ago = random.randint(0, 365)
        hour = random.choices(
            range(24),
            weights=[1,1,1,1,1,2,3,4,3,2,2,3,4,5,4,3,5,8,10,8,6,5,3,2],
            k=1
        )[0]
        order_time = start_date + timedelta(days=days_ago, hours=hour, 
                                            minutes=random.randint(0, 59))
        
        # Get menu prices first
        cursor.execute("SELECT item_id, price FROM Menu_Items WHERE item_id = ANY(%s)", 
                      (item_ids,))
        menu_prices = dict(cursor.fetchall())
        
        # Select 1-5 items for this order
        num_items = random.choices([1,2,3,4,5], weights=[10,30,35,20,5], k=1)[0]
        order_items = []
        total = Decimal('0.00')
        
        for _ in range(num_items):
            item_id = random.choice(item_ids)
            quantity = random.randint(1, 3)
            unit_price = menu_prices[item_id]
            subtotal = unit_price * quantity
            total += subtotal
            order_items.append((item_id, quantity, unit_price, subtotal))
        
        # Insert order
        cursor.execute("""
            INSERT INTO Orders (customer_id, store_id, order_timestamp, total_amount)
            VALUES (%s, %s, %s, %s)
            RETURNING order_id
        """, (customer_id, store_id, order_time, total))
        
        order_id = cursor.fetchone()[0]
        order_ids.append(order_id)
        
        # Prepare order items
        for item_id, quantity, unit_price, subtotal in order_items:
            order_items_data.append((order_id, item_id, quantity, unit_price, subtotal))
        
        if (i + 1) % 1000 == 0:
            print(f"  Progress: {i+1}/{TARGET_ORDERS}", end='\r')
            conn.commit()
    
    conn.commit()
    print(f"\n  ✓ Inserted {len(order_ids)} orders")
    
    # Insert order items in batches
    print("  Inserting order items...")
    cursor.executemany("""
        INSERT INTO Order_Items (order_id, item_id, quantity, unit_price, subtotal)
        VALUES (%s, %s, %s, %s, %s)
    """, order_items_data)
    
    conn.commit()
    print(f"  ✓ Inserted {len(order_items_data)} order items")
    
    return order_ids


def verify_data(conn):
    """Verify data was inserted correctly"""
    print("\n📊 Verifying Data...")
    cursor = conn.cursor()
    
    tables = [
        'Stores', 'Customers', 'Ingredients', 'Menu_Items', 
        'Recipe_Ingredients', 'Orders', 'Order_Items'
    ]
    
    print("\n  Table Row Counts:")
    print("  " + "="*50)
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table:20} {count:>10,} rows")
    
    cursor.close()


def main():
    """Main execution function"""
    print("="*60)
    print("  RushMore Pizzeria Database Population Script")
    print("="*60)
    
    # Validate configuration
    if not all([DB_CONFIG['host'], DB_CONFIG['user'], DB_CONFIG['password']]):
        print("\n✗ ERROR: Database credentials not found!")
        print("  Please set DB_HOST, DB_USER, and DB_PASSWORD in your .env file")
        return
    
    try:
        # Connect to database
        conn = get_connection()
        
        # Populate tables in correct order (respecting foreign keys)
        store_ids = populate_stores(conn)
        customer_ids = populate_customers(conn)
        ingredient_ids = populate_ingredients(conn)
        item_ids = populate_menu_items(conn, ingredient_ids)
        order_ids = populate_orders(conn, customer_ids, store_ids, item_ids)
        
        # Verify
        verify_data(conn)
        
        print("\n" + "="*60)
        print("  ✓ Database population completed successfully!")
        print("="*60)
        
        conn.close()
        
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        raise


if __name__ == "__main__":
    main()