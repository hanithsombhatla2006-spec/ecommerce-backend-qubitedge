"""
main.py
-------
Entry point for the Mini E-Commerce Backend System.

Menu hierarchy:
  Main Menu
  ├── 1. Customer Portal
  │     ├── 1. Register
  │     ├── 2. Login  →  Customer Menu
  │     │         ├── 1. View Products
  │     │         ├── 2. Search Products
  │     │         ├── 3. Add to Cart
  │     │         ├── 4. View Cart
  │     │         ├── 5. Update Cart Quantity
  │     │         ├── 6. Remove from Cart
  │     │         ├── 7. Place Order
  │     │         ├── 8. Order History
  │     │         └── 9. Logout
  ├── 2. Admin Portal
  │     └── Login  →  Admin Menu
  │               ├── 1. Add Product
  │               ├── 2. Update Product
  │               ├── 3. Delete Product
  │               ├── 4. View Inventory
  │               ├── 5. Low Stock Alert
  │               ├── 6. Sales Report
  │               ├── 7. Top Selling Products
  │               └── 8. Logout
  └── 3. Exit
"""

import os
import sys

# Make sure we can import sibling modules regardless of CWD
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import initialize_database
from user     import register_user, login_user, login_admin
from product  import (
    view_products, search_products,
    add_product, update_product, delete_product,
    view_inventory, low_stock_alert,
)
from cart   import add_to_cart, view_cart, update_cart_quantity, remove_from_cart
from order  import place_order, view_order_history
from reports import show_sales_report, show_top_selling_products


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def clear_screen() -> None:
    """Clear the terminal for a cleaner UI (works on Windows & Unix)."""
    os.system("cls" if os.name == "nt" else "clear")


def press_enter() -> None:
    """Pause until the user presses Enter."""
    input("\n  Press Enter to continue...")


def _menu_prompt(options: list[str], title: str) -> str:
    """
    Print a formatted menu and return the user's raw input.
    `options` is a list of option labels (numbered automatically).
    """
    print("\n" + "=" * 45)
    print(f"  {title}")
    print("=" * 45)
    for idx, opt in enumerate(options, start=1):
        print(f"  [{idx}] {opt}")
    print("  [0] " + options[-1].replace(options[-1], "Exit" if title == "MAIN MENU" else "Back / Logout"))
    print("-" * 45)
    return input("  Enter choice: ").strip()


# ---------------------------------------------------------------------------
# Customer menu
# ---------------------------------------------------------------------------

def customer_menu(user: dict) -> None:
    """Interactive menu for a logged-in customer."""
    while True:
        clear_screen()
        print("\n" + "=" * 45)
        print(f"  CUSTOMER MENU  |  Hello, {user['name']}!")
        print("=" * 45)
        print("  [1] View Products")
        print("  [2] Search Products")
        print("  [3] Add to Cart")
        print("  [4] View Cart")
        print("  [5] Update Cart Quantity")
        print("  [6] Remove from Cart")
        print("  [7] Place Order")
        print("  [8] Order History")
        print("  [0] Logout")
        print("-" * 45)

        choice = input("  Enter choice: ").strip()

        if choice == "1":
            view_products()
            press_enter()

        elif choice == "2":
            search_products()
            press_enter()

        elif choice == "3":
            add_to_cart(user["user_id"])
            press_enter()

        elif choice == "4":
            view_cart(user["user_id"])
            press_enter()

        elif choice == "5":
            update_cart_quantity(user["user_id"])
            press_enter()

        elif choice == "6":
            remove_from_cart(user["user_id"])
            press_enter()

        elif choice == "7":
            place_order(user["user_id"], user["name"])
            press_enter()

        elif choice == "8":
            view_order_history(user["user_id"])
            press_enter()

        elif choice == "0":
            print(f"\n  [OK] Logged out. See you soon, {user['name']}!")
            press_enter()
            break

        else:
            print("  [!] Invalid option. Please try again.")
            press_enter()


# ---------------------------------------------------------------------------
# Admin menu
# ---------------------------------------------------------------------------

def admin_menu(admin: dict) -> None:
    """Interactive menu for a logged-in admin."""
    while True:
        clear_screen()
        print("\n" + "=" * 45)
        print(f"  ADMIN MENU  |  {admin['name']}")
        print("=" * 45)
        print("  [1] Add Product")
        print("  [2] Update Product")
        print("  [3] Delete Product")
        print("  [4] View Inventory")
        print("  [5] Low Stock Alert")
        print("  [6] Sales Report")
        print("  [7] Top Selling Products")
        print("  [0] Logout")
        print("-" * 45)

        choice = input("  Enter choice: ").strip()

        if choice == "1":
            add_product()
            press_enter()

        elif choice == "2":
            update_product()
            press_enter()

        elif choice == "3":
            delete_product()
            press_enter()

        elif choice == "4":
            view_inventory()
            press_enter()

        elif choice == "5":
            low_stock_alert()
            press_enter()

        elif choice == "6":
            show_sales_report()
            press_enter()

        elif choice == "7":
            show_top_selling_products()
            press_enter()

        elif choice == "0":
            print(f"\n  [OK] Admin logged out.")
            press_enter()
            break

        else:
            print("  [!] Invalid option. Please try again.")
            press_enter()


# ---------------------------------------------------------------------------
# Customer portal (register / login sub-menu)
# ---------------------------------------------------------------------------

def customer_portal() -> None:
    """Pre-login menu for the customer portal."""
    while True:
        clear_screen()
        print("\n" + "=" * 45)
        print("         CUSTOMER PORTAL")
        print("=" * 45)
        print("  [1] Register")
        print("  [2] Login")
        print("  [0] Back to Main Menu")
        print("-" * 45)

        choice = input("  Enter choice: ").strip()

        if choice == "1":
            register_user()
            press_enter()

        elif choice == "2":
            user = login_user()
            if user:
                press_enter()
                customer_menu(user)

        elif choice == "0":
            break

        else:
            print("  [!] Invalid option.")
            press_enter()


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

def main() -> None:
    """Application entry point."""
    # Initialise the database (creates tables and seeds admin account)
    initialize_database()

    while True:
        clear_screen()
        print("\n" + "=" * 45)
        print("    MINI E-COMMERCE BACKEND SYSTEM")
        print("=" * 45)
        print("  [1] Customer Portal")
        print("  [2] Admin Portal")
        print("  [0] Exit")
        print("-" * 45)

        choice = input("  Enter choice: ").strip()

        if choice == "1":
            customer_portal()

        elif choice == "2":
            admin = login_admin()
            if admin:
                press_enter()
                admin_menu(admin)

        elif choice == "0":
            clear_screen()
            print("\n  Thank you for using Mini E-Commerce System. Goodbye!\n")
            sys.exit(0)

        else:
            print("  [!] Invalid option. Please try again.")
            press_enter()


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    main()
