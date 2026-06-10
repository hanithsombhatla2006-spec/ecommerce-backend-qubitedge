"""
reports.py
----------
Admin-only reporting:
  - Total orders placed
  - Total revenue generated
  - Top-selling products (by quantity sold)
"""

import sqlite3
from database import get_connection


def show_sales_report() -> None:
    """
    Aggregate report showing:
      1. Total number of orders.
      2. Total revenue.
      3. Revenue breakdown by date (last 10 days).
    """
    print("\n" + "=" * 50)
    print("              SALES REPORT")
    print("=" * 50)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        # --- Overall totals ---
        cursor.execute("SELECT COUNT(*) AS total_orders, SUM(total_amount) AS revenue FROM orders")
        row = cursor.fetchone()
        total_orders  = row["total_orders"]  or 0
        total_revenue = row["revenue"]        or 0.0

        print(f"  Total Orders Placed  : {total_orders}")
        print(f"  Total Revenue        : ${total_revenue:,.2f}")

        # --- Daily breakdown (last 10 dates that have orders) ---
        cursor.execute(
            """
            SELECT DATE(order_date)        AS day,
                   COUNT(*)               AS orders,
                   SUM(total_amount)      AS revenue
              FROM orders
             GROUP BY day
             ORDER BY day DESC
             LIMIT 10
            """
        )
        daily = cursor.fetchall()

        if daily:
            print("\n  Recent Daily Breakdown (up to last 10 days):")
            print(f"  {'Date':<14} {'Orders':>8} {'Revenue':>14}")
            print("  " + "-" * 38)
            for d in daily:
                print(
                    f"  {d['day']:<14} {d['orders']:>8} "
                    f"  ${d['revenue']:>11.2f}"
                )

    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()

    print("=" * 50)


def show_top_selling_products(limit: int = 10) -> None:
    """
    Display the top-selling products ranked by total units sold.
    Defaults to top 10.
    """
    print("\n" + "=" * 60)
    print("            TOP-SELLING PRODUCTS")
    print("=" * 60)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            f"""
            SELECT COALESCE(p.product_name, '[deleted]') AS product_name,
                   COALESCE(p.category, 'N/A')           AS category,
                   SUM(oi.quantity)                       AS total_sold,
                   SUM(oi.quantity * oi.price)            AS total_revenue
              FROM order_items oi
         LEFT JOIN products p ON oi.product_id = p.product_id
             GROUP BY oi.product_id
             ORDER BY total_sold DESC
             LIMIT {limit}
            """
        )
        rows = cursor.fetchall()

        if not rows:
            print("  No sales data available yet.")
        else:
            print(
                f"  {'#':<4} {'Product':<28} {'Category':<16} "
                f"{'Sold':>6} {'Revenue':>12}"
            )
            print("  " + "-" * 68)
            for rank, row in enumerate(rows, start=1):
                print(
                    f"  {rank:<4} {row['product_name']:<28} "
                    f"{row['category']:<16} "
                    f"{row['total_sold']:>6}  ${row['total_revenue']:>9.2f}"
                )
            print("  " + "-" * 68)

    except sqlite3.Error as e:
        print(f"  [!] Database error: {e}")
    finally:
        conn.close()
