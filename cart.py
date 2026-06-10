"""
cart.py
-------
Shopping-cart operations for logged-in customers:
  - Add product to cart
  - View cart
  - Update item quantity
  - Remove item from cart
  - Calculate cart total
"""

import sqlite3
from database import get_connection
from product import view_products, get_product_by_id


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get_cart_items(cursor: sqlite3.Cursor, user_id: int) -> list[dict]:
    """Return all cart items for a user with product details joined."""
    cursor.execute(
        """
        SELECT c.cart_id,
               c.product_id,
               p.product_name,
               p.category,
               p.price,
               c.quantity,
               (p.price * c.quantity) AS subtotal
          FROM cart c
          JOIN products p ON c.product_id = p.product_id
         WHERE c.user_id = ?
         ORDER BY p.product_name
        """,
        (user_id,),
    )
    return [dict(row) for row in cursor.fetchall()]


def _print_cart(items: list[dict]) -> float:
    """Print cart contents and return the grand total."""
    if not items:
        print("\n  Your cart is empty.")
        return 0.0

    print(
        f"\n  {'#':<4} {'Product':<28} {'Price':>9} {'Qty':>5} {'Subtotal':>11}"
    )
    print("  " + "-" * 60)

    total = 0.0
    for idx, item in enumerate(items, start=1):
        print(
            f"  {idx:<4} {item['product_name']:<28} "
            f"${item['price']:>8.2f} {item['quantity']:>5} "
            f"  ${item['subtotal']:>9.2f}"
        )
        total += item["subtotal"]

    print("  " + "-" * 60)
    print(f"  {'TOTAL':>49}  ${total:>9.2f}")
    return total


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def add_to_cart(user_id: int) -> None:
    """
    Show available products, prompt for product ID and quantity,
    then add/update the cart entry for this user.
    """
    print("\n" + "=" * 45)
    print("             ADD TO CART")
    print("=" * 45)

    view_products()

    try:
        pid = int(input("\n  Enter Product ID to add: ").strip())
    except ValueError:
        print("  [!] Invalid product ID.")
        return

    product = get_product_by_id(pid)
    if not product:
        print("  [!] Product not found.")
        return

    if product["stock_quantity"] == 0:
        print("  [!] This product is currently out of stock.")
        return

    try:
        qty = int(input(f"  Quantity (available: {product['stock_quantity']}): ").strip())
        if qty <= 0:
            raise ValueError
    except ValueError:
        print("  [!] Quantity must be a positive integer.")
        return

    if qty > product["stock_quantity"]:
        print(
            f"  [!] Only {product['stock_quantity']} unit(s) available."
        )
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Check if this product is already in the cart
        cursor.execute(
            "SELECT cart_id, quantity FROM cart WHERE user_id = ? AND product_id = ?",
            (user_id, pid),
        )
        existing = cursor.fetchone()

        if existing:
            new_qty = existing["quantity"] + qty
            if new_qty > product["stock_quantity"]:
                print(
                    f"  [!] Cannot add {qty} more – you already have "
                    f"{existing['quantity']} in your cart and only "
                    f"{product['stock_quantity']} are in stock."
                )
                return
            cursor.execute(
                "UPDATE cart SET quantity = ? WHERE cart_id = ?",
                (new_qty, existing["cart_id"]),
            )
            print(f"\n  [OK] Updated quantity to {new_qty} for '{product['product_name']}'.")
        else:
            cursor.execute(
                "INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)",
                (user_id, pid, qty),
            )
            print(f"\n  [OK] '{product['product_name']}' added to cart (qty: {qty}).")

        conn.commit()
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def view_cart(user_id: int) -> float:
    """
    Display the current user's cart.
    Returns the cart total (useful for the order module).
    """
    print("\n" + "=" * 45)
    print("               YOUR CART")
    print("=" * 45)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        items = _get_cart_items(cursor, user_id)
        return _print_cart(items)
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
        return 0.0
    finally:
        conn.close()


def update_cart_quantity(user_id: int) -> None:
    """Allow the customer to change the quantity of a cart item."""
    print("\n" + "=" * 45)
    print("          UPDATE CART QUANTITY")
    print("=" * 45)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        items = _get_cart_items(cursor, user_id)
        if not items:
            print("\n  Your cart is empty.")
            return

        _print_cart(items)

        try:
            choice = int(input("\n  Enter item # to update: ").strip())
            if choice < 1 or choice > len(items):
                raise ValueError
        except ValueError:
            print("  [!] Invalid selection.")
            return

        item = items[choice - 1]

        # Fetch current stock
        product = get_product_by_id(item["product_id"])
        if not product:
            print("  [!] Product no longer exists.")
            return

        try:
            new_qty = int(input(
                f"  New quantity for '{item['product_name']}' "
                f"(max: {product['stock_quantity']}): "
            ).strip())
            if new_qty <= 0:
                raise ValueError
        except ValueError:
            print("  [!] Quantity must be a positive integer.")
            return

        if new_qty > product["stock_quantity"]:
            print(f"  [!] Only {product['stock_quantity']} unit(s) available.")
            return

        cursor.execute(
            "UPDATE cart SET quantity = ? WHERE cart_id = ?",
            (new_qty, item["cart_id"]),
        )
        conn.commit()
        print(f"\n  [OK] Quantity updated to {new_qty}.")
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def remove_from_cart(user_id: int) -> None:
    """Remove a selected item from the cart."""
    print("\n" + "=" * 45)
    print("          REMOVE FROM CART")
    print("=" * 45)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        items = _get_cart_items(cursor, user_id)
        if not items:
            print("\n  Your cart is empty.")
            return

        _print_cart(items)

        try:
            choice = int(input("\n  Enter item # to remove: ").strip())
            if choice < 1 or choice > len(items):
                raise ValueError
        except ValueError:
            print("  [!] Invalid selection.")
            return

        item = items[choice - 1]
        cursor.execute("DELETE FROM cart WHERE cart_id = ?", (item["cart_id"],))
        conn.commit()
        print(f"\n  [OK] '{item['product_name']}' removed from cart.")
    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()


def clear_cart(user_id: int, conn: sqlite3.Connection | None = None) -> None:
    """
    Remove all items from a user's cart.
    Accepts an optional open connection so it can participate in a
    larger transaction (used by the order module).
    """
    close_after = conn is None
    if conn is None:
        conn = get_connection()
    try:
        conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        if close_after:
            conn.commit()
    finally:
        if close_after:
            conn.close()


def get_cart_items_for_order(user_id: int) -> list[dict]:
    """
    Return cart items for the order module.
    Does NOT print anything – just returns the data.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        return _get_cart_items(cursor, user_id)
    except sqlite3.Error:
        return []
    finally:
        conn.close()
