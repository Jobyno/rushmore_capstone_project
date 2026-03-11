# RushMore Pizzeria Enterprise Database System

## 📋 Project Overview

This project delivers a production-ready, cloud-hosted PostgreSQL database system for RushMore Pizzeria, replacing their previous JSON-based order management system with a robust, scalable RDBMS solution.

### Business Context
RushMore Pizzeria has outgrown their simple file-based system and needs a professional database that can:
- Handle multiple store locations
- Support concurrent access by multiple users
- Provide fast, reliable queries for analytics
- Maintain data integrity with proper relationships
- Scale to thousands of orders per day

### Solution Architecture
- **Database**: PostgreSQL 15+ (Cloud-hosted on Azure/GCP)
- **Data Volume**: 2,000+ customers, 8,000+ orders, 15,000+ order items
- **Security**: Masked synthetic data for testing (Faker library)
- **Normalization**: 3rd Normal Form (3NF) schema design

---

## 🏗️ Database Schema

### Entity-Relationship Model

The database consists of 7 core tables:

1. **Stores** - Physical pizzeria locations
2. **Customers** - Customer PII (Personally Identifiable Information)
3. **Ingredients** - Raw ingredients inventory
4. **Menu_Items** - Product catalog (pizzas, drinks, sides, desserts)
5. **Recipe_Ingredients** - Junction table linking menu items to ingredients
6. **Orders** - Master transaction table
7. **Order_Items** - Line items for each order

### Key Relationships

```
Stores (1) ─────< (M) Orders
Customers (1) ───< (M) Orders
Orders (1) ──────< (M) Order_Items
Menu_Items (1) ──< (M) Order_Items
Menu_Items (1) ──< (M) Recipe_Ingredients
Ingredients (1) ─< (M) Recipe_Ingredients
```

### Normalization Features

✓ **1NF**: All columns contain atomic values  
✓ **2NF**: No partial dependencies on composite keys  
✓ **3NF**: No transitive dependencies  
✓ **Proper indexing** on foreign keys and frequently queried columns  
✓ **Data integrity** enforced through constraints and foreign keys

---

## 📦 Project Structure

```
rushmore-db-project/
│
├── rushmore_schema.sql              # Complete database schema
├── populate_db.py                   # Data population script
├── analytics_queries_complete.sql   # Business analytics queries
├── requirements_complete.txt        # Python dependencies
├── .env.template                    # Environment variable template
├── README.md                        # This file
├── DEPLOYMENT_GUIDE.md             # Step-by-step deployment instructions
└── rushmore_erd.png                # Entity-Relationship Diagram
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Access to Azure or GCP account
- pgAdmin or DBeaver (database management tool)
- Git (for version control)

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/rushmore-db-capstone.git
cd rushmore-db-capstone
```

### Step 2: Install Dependencies

```bash
pip install -r requirements_complete.txt
```

### Step 3: Configure Database Connection

1. Copy the environment template:
```bash
cp .env.template .env
```

2. Edit `.env` with your database credentials:
```bash
DB_HOST=your-database-host.postgres.database.azure.com
DB_NAME=rushmore_db
DB_USER=your_username
DB_PASSWORD=your_password
DB_PORT=5432
```

### Step 4: Deploy Schema to Cloud

1. Connect to your cloud database using pgAdmin or psql
2. Run the schema file:
```bash
psql -h your-host -U your-user -d rushmore_db -f rushmore_schema.sql
```

Or in pgAdmin:
- Tools → Query Tool
- Open `rushmore_schema.sql`
- Execute (F5)

### Step 5: Populate Database

```bash
python populate_db.py
```

Expected output:
```
============================================================
  RushMore Pizzeria Database Population Script
============================================================
✓ Connected to database: rushmore_db at your-host

📍 Populating Stores...
  ✓ Inserted 5 stores

👥 Populating Customers...
  ✓ Inserted 2000 customers

🥬 Populating Ingredients...
  ✓ Inserted 50 ingredients

🍕 Populating Menu Items and Recipes...
  ✓ Inserted 30 menu items with recipes

📦 Populating Orders...
  ✓ Inserted 8000 orders
  ✓ Inserted 24000 order items

📊 Verifying Data...
  Table Row Counts:
  ==================================================
  Stores                        5 rows
  Customers                 2,000 rows
  Ingredients                  50 rows
  Menu_Items                   30 rows
  Recipe_Ingredients          180 rows
  Orders                    8,000 rows
  Order_Items              24,000 rows

============================================================
  ✓ Database population completed successfully!
============================================================
```

### Step 6: Run Analytics

Connect your BI tool (Power BI, Tableau, Looker Studio) or run queries directly:

```bash
psql -h your-host -U your-user -d rushmore_db -f analytics_queries_complete.sql
```

---

## 📊 Analytics Queries

The project includes 15 comprehensive business intelligence queries:

### Core Business Questions (Required)

1. **Total Sales Revenue Per Store** - Which locations are most profitable?
2. **Top 10 Most Valuable Customers** - Who are our VIPs?
3. **Most Popular Menu Item** - What sells best?
4. **Busiest Hours of the Day** - When do we need most staff?
5. Sales trends by day of week
6. Customer segmentation by order frequency
7. Product category performance
8. Store performance comparison
9. Monthly sales trends
10. Ingredient usage analysis
11. Customer retention analysis
12. Pizza size preferences
13. Peak vs off-peak performance
14. Customer lifetime value distribution

---

## 🔐 Security & Privacy

### Data Masking
All customer data is generated using the **Faker** library:
- No real customer information is stored
- Email addresses are fake
- Phone numbers follow valid formats but are fictional
- Addresses are synthetic

### Best Practices Implemented
- Database credentials stored in environment variables
- `.env` file excluded from version control
- SSL/TLS connection to cloud database (recommended)
- Foreign key constraints prevent data corruption
- Check constraints validate data integrity

---

## 🛠️ Technical Details

### Database Features

**Constraints:**
- Primary keys on all tables
- Foreign keys with appropriate ON DELETE behaviors
- Check constraints for data validation
- Unique constraints on emails and phone numbers

**Indexes:**
- Primary key indexes (automatic)
- Foreign key indexes for join performance
- Indexes on frequently filtered columns (city, category, timestamps)

**Views:**
- `daily_sales_summary` - Aggregated daily sales by store
- `popular_menu_items` - Menu item rankings
- `customer_lifetime_value` - Customer value metrics

### Performance Optimization

- Batch inserts for large datasets
- Transaction management for data consistency
- Indexed columns for query performance
- Normalized schema reduces data redundancy

---

## 📈 Expected Results

After successful deployment and population:

| Metric | Target | Actual |
|--------|--------|--------|
| Stores | 5 | ✓ |
| Customers | 2,000+ | ✓ |
| Ingredients | 50 | ✓ |
| Menu Items | 30 | ✓ |
| Orders | 8,000+ | ✓ |
| Order Items | 15,000+ | ✓ |

**Total Revenue:** ~$200,000+ in test data  
**Database Size:** ~50-100 MB  
**Query Performance:** <100ms for most analytics queries

---

## 🐛 Troubleshooting

### Common Issues

**Issue: psycopg2 installation fails**
```bash
# Solution: Install binary version
pip install psycopg2-binary
```

**Issue: Connection refused**
```bash
# Solutions:
# 1. Check firewall rules allow your IP
# 2. Verify database is running
# 3. Confirm credentials in .env
# 4. Check VPC/network settings
```

**Issue: Duplicate key violations**
```bash
# Solution: Drop and recreate tables
psql -h your-host -U your-user -d rushmore_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
# Then re-run schema.sql
```

**Issue: Faker generates duplicate emails/phones**
```bash
# Expected behavior - script handles this with try/except
# Some records may be skipped, final count might be slightly less than target
```

---

## 🎯 Learning Outcomes

This project demonstrates proficiency in:

✓ **Database Design** - ERD creation, normalization, schema modeling  
✓ **Cloud Deployment** - Azure/GCP database provisioning and configuration  
✓ **SQL Programming** - DDL, DML, constraints, indexes, views  
✓ **Python Integration** - psycopg2, environment management, data generation  
✓ **Data Engineering** - ETL processes, data masking, bulk operations  
✓ **Business Analytics** - Writing queries to answer business questions  
✓ **Documentation** - Professional README, deployment guides, code comments

---

## 📚 Additional Resources

### Documentation
- [PostgreSQL Official Docs](https://www.postgresql.org/docs/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)
- [Faker Documentation](https://faker.readthedocs.io/)

### Cloud Providers
- [Azure Database for PostgreSQL](https://azure.microsoft.com/en-us/services/postgresql/)

### Tools
- [pgAdmin](https://www.pgadmin.org/) - PostgreSQL management
- [draw.io](https://app.diagrams.net/) - ERD diagram tool




