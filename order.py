"""
order.py
--------
Order placement, bill generation, stock deduction, and order history.

Flow:
  1. Fetch cart items.
  2. Validate stock for each item.
  3. Begin a single DB transaction:
       a. Insert into `orders`.
       b. Insert each item into `order_items`.
       c. Deduct stock from `products`.
       d. Clear the cart.
  4. Print receipt / bill.
"""

import sqlite3
from datetime import datetime
from database import get_connection
from cart import get_cart_items_for_order, clear_cart


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _generate_bill(order_id: int, user_name: str, items: list[dict], total: float) -> None:
    """Print a formatted receipt to the terminal."""
    border = "=" * 55
    thin   = "-" * 55

    print("\n" + border)
    print("            MINI E-COMMERCE STORE")
    print("            ORDER RECEIPT / BILL")
    print(border)
    print(f"  Order ID    : #{order_id}")
    print(f"  Customer    : {user_name}")
    print(f"  Date & Time : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(thin)
    print(f"  {'Product':<28} {'Price':>8} {'Qty':>4} {'Subtotal':>10}")
    print(thin)

    for item in items:
        subtotal = item["price"] * item["quantity"]
        print(
            f"  {item['product_name']:<28} ${item['price']:>7.2f} "
            f"{item['quantity']:>4}  ${subtotal:>8.2f}"
        )

    print(thin)
    print(f"  {'GRAND TOTAL':>43}  ${total:>8.2f}")
    print(border)
    print("  Thank you for shopping with us! Come again!")
    print(border + "\n")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def place_order(user_id: int, user_name: str) -> None:
    """
    Convert the customer's cart into a confirmed order.
    Validates stock, records the order, deducts inventory, clears cart.
    """
    items = get_cart_items_for_order(user_id)

    if not items:
        print("\n  [!] Your cart is empty. Add products before placing an order.")
        return

    # ---- Show order summary ----
    print("\n" + "=" * 45)
    print("           ORDER SUMMARY")
    print("=" * 45)
    total = 0.0
    for item in items:
        sub = item["price"] * item["quantity"]
        print(f"  {item['product_name']:<28} x{item['quantity']}  ${sub:.2f}")
        total += sub
    print("  " + "-" * 43)
    print(f"  {'TOTAL':>37}  ${total:.2f}")

    confirm = input("\n  Confirm order? (yes/no): ").strip().lower()
    if confirm != "yes":
        print("  [i] Order cancelled.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        # -- Re-check stock inside the transaction for safety --
        for item in items:
            cursor.execute(
                "SELECT stock_quantity FROM products WHERE product_id = ?",
                (item["product_id"],),
            )
            row = cursor.fetchone()
            if not row:
                print(f"  [!] Product '{item['product_name']}' no longer exists.")
                conn.close()
                return
            if row["stock_quantity"] < item["quantity"]:
                print(
                    f"  [!] Insufficient stock for '{item['product_name']}' "
                    f"(available: {row['stock_quantity']}, requested: {item['quantity']})."
                )
                conn.close()
                return

        # -- Insert order header --
        order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO orders (user_id, order_date, total_amount) VALUES (?, ?, ?)",
            (user_id, order_date, total),
        )
        order_id = cursor.lastrowid

        # -- Insert order line items & deduct stock --
        for item in items:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) "
                "VALUES (?, ?, ?, ?)",
                (order_id, item["product_id"], item["quantity"], item["price"]),
            )
            cursor.execute(
                "UPDATE products SET stock_quantity = stock_quantity - ? "
                "WHERE product_id = ?",
                (item["quantity"], item["product_id"]),
            )

        # -- Clear the cart inside the same connection/transaction --
        conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))

        conn.commit()

        # -- Print receipt --
        _generate_bill(order_id, user_name, items, total)

    except sqlite3.Error as e:
        conn.rollback()
        print(f"  [!] Order failed due to database error: {e}")
    finally:
        conn.close()


def view_order_history(user_id: int) -> None:
    """Display all past orders and their line items for the customer."""
    print("\n" + "=" * 55)
    print("               ORDER HISTORY")
    print("=" * 55)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY order_date DESC",
            (user_id,),
        )
        orders = [dict(r) for r in cursor.fetchall()]

        if not orders:
            print("  You have not placed any orders yet.")
            conn.close()
            return

        for order in orders:
            print(f"\n  Order #{order['order_id']}  |  {order['order_date']}  |  Total: ${order['total_amount']:.2f}")
            print("  " + "-" * 53)
            print(f"  {'Product':<30} {'Qty':>5} {'Unit Price':>12} {'Subtotal':>10}")
            print("  " + "-" * 53)

            cursor.execute(
                """
                SELECT oi.quantity, oi.price,
                       COALESCE(p.product_name, '[deleted product]') AS product_name
                  FROM order_items oi
             LEFT JOIN products p ON oi.product_id = p.product_id
                 WHERE oi.order_id = ?
                """,
                (order["order_id"],),
            )
            line_items = cursor.fetchall()
            for li in line_items:
                sub = li["quantity"] * li["price"]
                print(
                    f"  {li['product_name']:<30} {li['quantity']:>5} "
                    f"  ${li['price']:>9.2f}  ${sub:>8.2f}"
                )

            print("  " + "-" * 53)

    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()
