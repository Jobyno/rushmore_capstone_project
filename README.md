# 🍕 RushMore Pizzeria Enterprise Database System

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15%2B-336791?logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Cloud](https://img.shields.io/badge/Cloud-Azure%20%7C%20GCP-0078D4)
![Schema](https://img.shields.io/badge/Schema-3NF-success)
![Data](https://img.shields.io/badge/Data-Synthetic%20(Faker)-orange)

A production-ready, cloud-hosted PostgreSQL database for **RushMore Pizzeria**, replacing a JSON file-based order management system with a scalable, normalized relational database built for multi-store operations and business analytics.

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Database Schema](#-database-schema)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Analytics Queries](#-analytics-queries)
- [Security & Privacy](#-security--privacy)
- [Technical Details](#-technical-details)
- [Expected Results](#-expected-results)
- [Troubleshooting](#-troubleshooting)
- [Learning Outcomes](#-learning-outcomes)
- [Resources](#-resources)

---

## 📋 Overview

### The Problem

RushMore Pizzeria outgrew its file-based system. JSON files couldn't support multiple locations, concurrent users, or reliable reporting.

### The Solution

A normalized PostgreSQL database deployed to the cloud that:

| Requirement | How It's Met |
|---|---|
| Multiple store locations | Dedicated `Stores` table linked to all orders |
| Concurrent multi-user access | PostgreSQL MVCC and transaction management |
| Fast analytical queries | Indexes on foreign keys and frequently filtered columns, plus pre-built views |
| Data integrity | Primary, foreign, unique and check constraints |
| Scale to thousands of orders/day | Normalized 3NF design with batch-insert data loading |

---

## 🏛️ Architecture

| Component | Choice |
|---|---|
| **Database** | PostgreSQL 15+ |
| **Hosting** | Azure Database for PostgreSQL or Google Cloud SQL |
| **Data Loading** | Python 3.8+ with `psycopg2` |
| **Test Data** | Synthetic, generated with `Faker` |
| **Schema Design** | Third Normal Form (3NF) |
| **Data Volume** | 2,000+ customers · 8,000+ orders · 15,000+ order items |

---

## 🏗️ Database Schema

The database consists of **7 core tables**:

| Table | Description |
|---|---|
| `Stores` | Physical pizzeria locations |
| `Customers` | Customer details (PII — synthetic in this project) |
| `Ingredients` | Raw ingredient inventory |
| `Menu_Items` | Product catalog: pizzas, drinks, sides, desserts |
| `Recipe_Ingredients` | Junction table linking menu items to ingredients |
| `Orders` | Master transaction table |
| `Order_Items` | Line items belonging to each order |

### Entity-Relationship Diagram

```mermaid
erDiagram
    STORES      ||--o{ ORDERS             : "receives"
    CUSTOMERS   ||--o{ ORDERS             : "places"
    ORDERS      ||--|{ ORDER_ITEMS        : "contains"
    MENU_ITEMS  ||--o{ ORDER_ITEMS        : "appears in"
    MENU_ITEMS  ||--o{ RECIPE_INGREDIENTS : "is made with"
    INGREDIENTS ||--o{ RECIPE_INGREDIENTS : "is used in"
```

> A full diagram with column details is available in [`rushmore_erd.png`](rushmore_erd.png).

### Relationships

| Parent | Child | Cardinality |
|---|---|---|
| Stores | Orders | 1 : M |
| Customers | Orders | 1 : M |
| Orders | Order_Items | 1 : M |
| Menu_Items | Order_Items | 1 : M |
| Menu_Items | Recipe_Ingredients | 1 : M |
| Ingredients | Recipe_Ingredients | 1 : M |

`Menu_Items` and `Ingredients` share a many-to-many relationship, resolved through `Recipe_Ingredients`.

### Normalization

- ✅ **1NF** — All columns hold atomic values
- ✅ **2NF** — No partial dependencies on composite keys
- ✅ **3NF** — No transitive dependencies
- ✅ Indexes on foreign keys and frequently queried columns
- ✅ Integrity enforced through constraints and foreign keys

---

## 📦 Project Structure

```
rushmore-db-capstone/
├── rushmore_schema.sql              # Complete database schema (DDL)
├── populate_db.py                   # Synthetic data population script
├── analytics_queries_complete.sql   # Business analytics queries
├── requirements_complete.txt        # Python dependencies
├── .env.template                    # Environment variable template
├── DEPLOYMENT_GUIDE.md              # Step-by-step cloud deployment guide
├── rushmore_erd.png                 # Entity-Relationship Diagram
└── README.md                        # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- An Azure or GCP account with a provisioned PostgreSQL instance
- pgAdmin or DBeaver (or the `psql` CLI)
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/rushmore-db-capstone.git
cd rushmore-db-capstone
```

### 2. Install Dependencies

```bash
pip install -r requirements_complete.txt
```

### 3. Configure the Database Connection

```bash
cp .env.template .env
```

Edit `.env` with your credentials:

```ini
DB_HOST=your-database-host.postgres.database.azure.com
DB_NAME=rushmore_db
DB_USER=your_username
DB_PASSWORD=your_password
DB_PORT=5432
```

> ⚠️ Never commit `.env` to version control. It is already listed in `.gitignore`.

### 4. Deploy the Schema

**Using `psql`:**

```bash
psql -h your-host -U your-user -d rushmore_db -f rushmore_schema.sql
```

**Using pgAdmin:**

1. Open **Tools → Query Tool**
2. Open `rushmore_schema.sql`
3. Press **F5** to execute

### 5. Populate the Database

```bash
python populate_db.py
```

<details>
<summary><strong>Expected output</strong></summary>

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

</details>

### 6. Run the Analytics

Run the queries directly:

```bash
psql -h your-host -U your-user -d rushmore_db -f analytics_queries_complete.sql
```

Or connect a BI tool such as **Power BI**, **Tableau** or **Looker Studio** using the same credentials.

For detailed cloud provisioning steps, see [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md).

---

## 📊 Analytics Queries

`analytics_queries_complete.sql` answers the following business questions.

### Core Business Questions (Required)

| # | Query | Business Question |
|---|---|---|
| 1 | Total sales revenue per store | Which locations are most profitable? |
| 2 | Top 10 most valuable customers | Who are our VIP customers? |
| 3 | Most popular menu item | What sells best? |
| 4 | Busiest hours of the day | When do we need the most staff? |

### Extended Analytics

| # | Query | Purpose |
|---|---|---|
| 5 | Sales trends by day of week | Identify weekly demand patterns |
| 6 | Customer segmentation by order frequency | Group customers by engagement level |
| 7 | Product category performance | Compare pizzas, drinks, sides and desserts |
| 8 | Store performance comparison | Benchmark locations against each other |
| 9 | Monthly sales trends | Track growth and seasonality |
| 10 | Ingredient usage analysis | Support inventory and purchasing decisions |
| 11 | Customer retention analysis | Measure repeat business |
| 12 | Pizza size preferences | Guide pricing and prep planning |
| 13 | Peak vs off-peak performance | Compare revenue across time windows |
| 14 | Customer lifetime value distribution | Understand long-term customer value |

---

## 🔐 Security & Privacy

### Data Masking

All customer data is synthetic, generated with the [Faker](https://faker.readthedocs.io/) library:

- No real customer information is stored
- Email addresses are fake
- Phone numbers follow valid formats but are fictional
- Addresses are synthetic

### Best Practices

- Credentials are stored in environment variables, never in code
- `.env` is excluded from version control
- SSL/TLS connections to the cloud database are recommended
- Foreign key constraints prevent orphaned or corrupt records
- Check constraints validate data on insert and update

---

## 🛠️ Technical Details

### Constraints

- Primary keys on all tables
- Foreign keys with appropriate `ON DELETE` behaviors
- Check constraints for data validation
- Unique constraints on customer emails and phone numbers

### Indexes

- Primary key indexes (created automatically)
- Foreign key indexes for join performance
- Indexes on frequently filtered columns: city, category and timestamps

### Views

| View | Purpose |
|---|---|
| `daily_sales_summary` | Aggregated daily sales by store |
| `popular_menu_items` | Menu item popularity rankings |
| `customer_lifetime_value` | Per-customer value metrics |

### Performance Optimization

- Batch inserts for large datasets
- Transaction management for data consistency
- Indexed columns for fast query execution
- Normalized schema to minimize redundancy

---

## 📈 Expected Results

| Metric | Target | Status |
|---|---|---|
| Stores | 5 | ✅ |
| Customers | 2,000+ | ✅ |
| Ingredients | 50 | ✅ |
| Menu Items | 30 | ✅ |
| Orders | 8,000+ | ✅ |
| Order Items | 15,000+ (24,000 generated) | ✅ |

**Benchmarks**

- **Total revenue:** ~$200,000+ in test data
- **Database size:** ~50–100 MB
- **Query performance:** under 100 ms for most analytics queries

---

## 🐛 Troubleshooting

<details>
<summary><strong><code>psycopg2</code> installation fails</strong></summary>

Install the pre-compiled binary instead:

```bash
pip install psycopg2-binary
```

</details>

<details>
<summary><strong>Connection refused</strong></summary>

1. Check that firewall rules allow your IP address
2. Verify the database server is running
3. Confirm the credentials in `.env`
4. Check VPC and network settings on your cloud provider

</details>

<details>
<summary><strong>Duplicate key violations</strong></summary>

Reset the schema and redeploy:

```bash
psql -h your-host -U your-user -d rushmore_db \
  -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
psql -h your-host -U your-user -d rushmore_db -f rushmore_schema.sql
```

> ⚠️ **Warning:** This permanently deletes **all** tables and data in the `public` schema. Use it only on development or test databases.

</details>

<details>
<summary><strong>Faker generates duplicate emails or phone numbers</strong></summary>

This is expected. The script catches unique-constraint violations and skips those records, so final row counts may be slightly below target.

</details>

---

## 🎯 Learning Outcomes

This project demonstrates proficiency in:

- **Database Design** — ERD creation, normalization and schema modeling
- **Cloud Deployment** — Provisioning and configuring PostgreSQL on Azure/GCP
- **SQL Programming** — DDL, DML, constraints, indexes and views
- **Python Integration** — `psycopg2`, environment management and data generation
- **Data Engineering** — ETL processes, data masking and bulk operations
- **Business Analytics** — Writing queries that answer real business questions
- **Documentation** — READMEs, deployment guides and code comments

---

## 📚 Resources

**Documentation**
- [PostgreSQL Official Docs](https://www.postgresql.org/docs/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)
- [Faker Documentation](https://faker.readthedocs.io/)

**Cloud Providers**
- [Azure Database for PostgreSQL](https://learn.microsoft.com/azure/postgresql/)
- [Google Cloud SQL for PostgreSQL](https://cloud.google.com/sql/docs/postgres)

**Tools**
- [pgAdmin](https://www.pgadmin.org/) — PostgreSQL management
- [DBeaver](https://dbeaver.io/) — Universal database client
- [draw.io](https://www.drawio.com/) — ERD diagramming
