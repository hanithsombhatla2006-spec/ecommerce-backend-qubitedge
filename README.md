# Mini E-Commerce Backend System

> **Qubitedge Internship Project** — A fully functional, terminal-based e-commerce backend built with **Python 3** and **SQLite**.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Interface](https://img.shields.io/badge/Interface-Terminal%20CLI-black)]()

---

## Project Overview

The **Mini E-Commerce Backend System** is a menu-driven command-line application that simulates a real-world e-commerce backend. It supports two user roles — **Customer** and **Admin** — each with their own set of features.

The project was built as part of the **Qubitedge Internship** to demonstrate:

- Core Python programming skills
- SQL and database design with SQLite
- CRUD operations and relational data modelling
- Real-world business logic (inventory management, order processing, billing)
- Modular, maintainable application architecture

No web frameworks, GUI toolkits, or external packages are used. The entire application runs in the terminal using only Python's standard library.

---

## Features

### Customer Portal

| Feature | Description |
|---|---|
| Register | Create an account with name, e-mail, and password |
| Login | Authenticate with e-mail and password |
| View Products | Browse all available in-stock products |
| Search Products | Find products by name or category (partial match) |
| Add to Cart | Add items with quantity validation against live stock |
| View Cart | See all cart items with unit prices and subtotals |
| Update Cart | Adjust the quantity of any item in the cart |
| Remove from Cart | Delete individual items from the cart |
| Place Order | Confirm order, generate a printed bill, deduct stock atomically |
| Order History | View all past orders with full itemised breakdown |

### Admin Portal

| Feature | Description |
|---|---|
| Login | Authenticate with hardcoded admin credentials |
| Add Product | Insert a new product with name, category, price, and stock |
| Update Product | Modify any field of an existing product |
| Delete Product | Permanently remove a product (with confirmation prompt) |
| View Inventory | Full product list with current stock levels |
| Low Stock Alert | List all products with fewer than 5 units in stock |
| Sales Report | Total orders, total revenue, and daily breakdown |
| Top Selling Products | Products ranked by total units sold across all orders |

---

## Technologies Used

| Component | Technology |
|---|---|
| Language | Python 3 (3.8+) |
| Database | SQLite — via built-in `sqlite3` module |
| Interface | Terminal / Command-Line (menu-driven) |
| Standard Libraries | `sqlite3`, `datetime`, `os`, `sys` |
| External Dependencies | **None** |

---

## Database Schema

```sql
-- Users: customers and admin accounts
CREATE TABLE users (
    user_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL,
    email     TEXT    NOT NULL UNIQUE,
    password  TEXT    NOT NULL,
    role      TEXT    NOT NULL DEFAULT 'customer'  -- 'customer' | 'admin'
);

-- Products catalogue
CREATE TABLE products (
    product_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name   TEXT    NOT NULL,
    category       TEXT    NOT NULL,
    price          REAL    NOT NULL CHECK(price >= 0),
    stock_quantity INTEGER NOT NULL CHECK(stock_quantity >= 0)
);

-- Shopping cart (one row per user-product pair)
CREATE TABLE cart (
    cart_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(user_id)       ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    quantity   INTEGER NOT NULL CHECK(quantity > 0),
    UNIQUE (user_id, product_id)
);

-- Order headers
CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    order_date   TEXT    NOT NULL,
    total_amount REAL    NOT NULL
);

-- Order line items (snapshot of price at time of purchase)
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id      INTEGER NOT NULL REFERENCES orders(order_id)      ON DELETE CASCADE,
    product_id    INTEGER          REFERENCES products(product_id)   ON DELETE SET NULL,
    quantity      INTEGER NOT NULL,
    price         REAL    NOT NULL
);
```

### Entity Relationship Overview

```
users ──< orders ──< order_items >── products
users ──< cart   >── products
```

---

## Folder Structure

```
ecommerce-backend-qubitedge/
│
├── main.py          # Entry point — menu navigation and application flow
├── database.py      # DB connection, schema DDL, admin account seeding
├── user.py          # Customer registration, customer login, admin login
├── product.py       # Product CRUD (admin) + browse/search (customer)
├── cart.py          # Cart management — add, view, update, remove
├── order.py         # Order placement, receipt generation, order history
├── reports.py       # Admin sales reports and top-selling products
│
├── requirements.txt # No external packages required (stdlib only)
├── .gitignore       # Excludes __pycache__, .db files, venvs, IDE files
├── LICENSE          # MIT License
└── README.md        # This file
```

> **Note:** `ecommerce.db` is auto-generated on first run and is excluded from version control via `.gitignore`.

---

## Installation Instructions

### Prerequisites

- Python **3.8 or higher** — download from [python.org](https://www.python.org/downloads/)
- No additional packages required

### Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-backend-qubitedge.git
cd ecommerce-backend-qubitedge
```

### Run the Application

```bash
python main.py
```

On first launch the application will automatically:
1. Create the `ecommerce.db` SQLite database
2. Set up all five tables
3. Seed the default admin account

---

## Usage Instructions

### Starting the App

```
=============================================
    MINI E-COMMERCE BACKEND SYSTEM
=============================================
  [1] Customer Portal
  [2] Admin Portal
  [0] Exit
---------------------------------------------
  Enter choice:
```

### Default Admin Credentials

| Field    | Value             |
|----------|-------------------|
| E-mail   | `admin@shop.com`  |
| Password | `admin123`        |

### Typical Customer Workflow

1. Select `[1] Customer Portal`
2. Select `[1] Register` → enter name, e-mail, password
3. Select `[2] Login` → authenticate
4. Select `[1] View Products` → browse available products
5. Select `[3] Add to Cart` → pick a product and quantity
6. Select `[4] View Cart` → review selections
7. Select `[7] Place Order` → confirm and receive a printed receipt

### Typical Admin Workflow

1. Select `[2] Admin Portal` → login with admin credentials
2. Select `[1] Add Product` → fill in product details
3. Select `[4] View Inventory` → review current stock
4. Select `[5] Low Stock Alert` → check products running low
5. Select `[6] Sales Report` → view revenue and order totals
6. Select `[7] Top Selling Products` → see best performers

---

## Key Design Decisions

| Decision | Rationale |
|---|---|
| One connection per operation | Keeps transactions short and avoids SQLite locking issues |
| Foreign keys enforced | `PRAGMA foreign_keys = ON` set on every connection |
| Atomic order placement | Stock deduction + order insert + cart clear in one transaction with rollback |
| Row factory | `conn.row_factory = sqlite3.Row` allows column access by name |
| Input validation | All user inputs validated before any DB operation |

---

## Qubitedge Internship Compliance

| Requirement | Status |
|---|---|
| Python 3 only | YES |
| SQLite only (no other DB) | YES |
| Terminal menu-driven interface | YES |
| No Flask / Django / FastAPI | YES |
| No GUI frameworks | YES |
| No external dependencies | YES |
| CRUD operations implemented | YES |
| Modular architecture | YES |

---

## Future Improvements

- [ ] Password hashing (e.g., `hashlib` with salt — still stdlib only)
- [ ] Product categories as a separate normalised table
- [ ] Pagination for long product lists
- [ ] Customer profile update (name, password)
- [ ] Order cancellation within a time window
- [ ] Export sales report to CSV using `csv` module (stdlib)
- [ ] Multi-admin support with role-based permissions
- [ ] Product image path storage for future GUI integration

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

*Built as part of the Qubitedge Software Development Internship.*
