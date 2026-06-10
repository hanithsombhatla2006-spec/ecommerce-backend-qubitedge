"""
product.py
----------
All product-related operations:
  - Customer : view, search
  - Admin    : add, update, delete, view inventory, low-stock alert
"""

import sqlite3
from database import get_connection


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def _print_product_table(rows: list[dict]) -> None:
    """Render a formatted ASCII table of products."""
    if not rows:
        print("  (no products found)")
        return

    print(
        f"\n  {'ID':<5} {'Product Name':<28} {'Category':<18} "
        f"{'Price':>9} {'Stock':>7}"
    )
    print("  " + "-" * 70)
    for row in rows:
        print(
            f"  {row['product_id']:<5} {row['product_name']:<28} "
            f"{row['category']:<18} "
            f"  ${row['price']:>8.2f} {row['stock_quantity']:>7}"
        )
    print("  " + "-" * 70)


# ---------------------------------------------------------------------------
# Customer-facing functions
# ---------------------------------------------------------------------------

def view_products() -> None:
    """Display all available products (stock > 0)."""
    print("\n" + "=" * 45)
    print("            PRODUCT CATALOGUE")
    print("=" * 45)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM products WHERE stock_quantity > 0 ORDER BY category, product_name"
        )
        rows = [dict(r) for r in cursor.fetchall()]
        _print_product_table(rows)
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def search_products() -> None:
    """Search products by name or category (case-insensitive partial match)."""
    print("\n" + "=" * 45)
    print("            SEARCH PRODUCTS")
    print("=" * 45)

    keyword = input("  Enter product name or category to search: ").strip()
    if not keyword:
        print("  [!] Search keyword cannot be empty.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        pattern = f"%{keyword}%"
        cursor.execute(
            """
            SELECT * FROM products
            WHERE (product_name LIKE ? OR category LIKE ?)
              AND stock_quantity > 0
            ORDER BY category, product_name
            """,
            (pattern, pattern),
        )
        rows = [dict(r) for r in cursor.fetchall()]
        print(f"\n  Results for '{keyword}':")
        _print_product_table(rows)
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def get_product_by_id(product_id: int) -> dict | None:
    """Fetch a single product row by ID. Returns None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    except sqlite3.Error:
        return None
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Admin-facing functions
# ---------------------------------------------------------------------------

def add_product() -> None:
    """Prompt admin for product details and insert into the database."""
    print("\n" + "=" * 45)
    print("              ADD PRODUCT")
    print("=" * 45)

    name = input("  Product name   : ").strip()
    if not name:
        print("  [!] Product name cannot be empty.")
        return

    category = input("  Category       : ").strip()
    if not category:
        print("  [!] Category cannot be empty.")
        return

    try:
        price = float(input("  Price ($)      : ").strip())
        if price < 0:
            raise ValueError
    except ValueError:
        print("  [!] Price must be a non-negative number.")
        return

    try:
        stock = int(input("  Stock quantity : ").strip())
        if stock < 0:
            raise ValueError
    except ValueError:
        print("  [!] Stock quantity must be a non-negative integer.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO products (product_name, category, price, stock_quantity) "
            "VALUES (?, ?, ?, ?)",
            (name, category, price, stock),
        )
        conn.commit()
        print(f"\n  [OK] Product '{name}' added successfully (ID: {cursor.lastrowid}).")
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def update_product() -> None:
    """
    Allow admin to update one or more fields of an existing product.
    Pressing Enter on a field keeps the current value.
    """
    print("\n" + "=" * 45)
    print("             UPDATE PRODUCT")
    print("=" * 45)

    view_all_products_admin()

    try:
        pid = int(input("\n  Enter product ID to update: ").strip())
    except ValueError:
        print("  [!] Invalid ID.")
        return

    product = get_product_by_id(pid)
    if not product:
        print("  [!] Product not found.")
        return

    print(f"\n  Updating: {product['product_name']}  (press Enter to keep current value)")

    name_new = input(f"  New name     [{product['product_name']}]: ").strip()
    cat_new  = input(f"  New category [{product['category']}]: ").strip()

    price_new = input(f"  New price    [{product['price']:.2f}]: ").strip()
    try:
        price_val = float(price_new) if price_new else product["price"]
        if price_val < 0:
            raise ValueError
    except ValueError:
        print("  [!] Invalid price.")
        return

    stock_new = input(f"  New stock    [{product['stock_quantity']}]: ").strip()
    try:
        stock_val = int(stock_new) if stock_new else product["stock_quantity"]
        if stock_val < 0:
            raise ValueError
    except ValueError:
        print("  [!] Invalid stock quantity.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE products
               SET product_name   = ?,
                   category       = ?,
                   price          = ?,
                   stock_quantity = ?
             WHERE product_id = ?
            """,
            (
                name_new or product["product_name"],
                cat_new  or product["category"],
                price_val,
                stock_val,
                pid,
            ),
        )
        conn.commit()
        print("\n  [OK] Product updated successfully.")
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def delete_product() -> None:
    """Permanently remove a product from the database after confirmation."""
    print("\n" + "=" * 45)
    print("             DELETE PRODUCT")
    print("=" * 45)

    view_all_products_admin()

    try:
        pid = int(input("\n  Enter product ID to delete: ").strip())
    except ValueError:
        print("  [!] Invalid ID.")
        return

    product = get_product_by_id(pid)
    if not product:
        print("  [!] Product not found.")
        return

    confirm = input(
        f"  Are you sure you want to delete '{product['product_name']}'? (yes/no): "
    ).strip().lower()

    if confirm != "yes":
        print("  [i] Deletion cancelled.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM products WHERE product_id = ?", (pid,))
        conn.commit()
        print(f"\n  [OK] Product '{product['product_name']}' deleted.")
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def view_all_products_admin() -> None:
    """Display ALL products including out-of-stock ones (admin view)."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM products ORDER BY category, product_name")
        rows = [dict(r) for r in cursor.fetchall()]
        _print_product_table(rows)
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def view_inventory() -> None:
    """Admin: show full stock levels of all products."""
    print("\n" + "=" * 45)
    print("              INVENTORY")
    print("=" * 45)
    view_all_products_admin()


def low_stock_alert() -> None:
    """Admin: list products with stock_quantity < 5."""
    print("\n" + "=" * 45)
    print("           LOW STOCK ALERT  (< 5)")
    print("=" * 45)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM products WHERE stock_quantity < 5 ORDER BY stock_quantity"
        )
        rows = [dict(r) for r in cursor.fetchall()]
        if not rows:
            print("  [OK] All products have sufficient stock (>= 5 units).")
        else:
            _print_product_table(rows)
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()
