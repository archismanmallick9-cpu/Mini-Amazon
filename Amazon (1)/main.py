"""
main.py
Entry point for the Mini-Amazon console application.
Wires together UserManager, ProductCatalog, CartManager and OrderManager
behind two menus: the Welcome Menu and the (post-login) Store Menu.
"""

import sys

from users import UserManager
from products import ProductCatalog
from cart import CartManager
from orders import OrderManager


# ---------------------------------------------------------------------
# Small display / input helpers
# ---------------------------------------------------------------------

def print_header(title):
    print("\n" + "=" * 44)
    print(title.center(44))
    print("=" * 44)


def get_int_input(prompt):
    """Keep asking until the user provides a valid integer."""
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("  -> Please enter a whole number.")


def get_float_input(prompt):
    """Keep asking until the user provides a valid non-negative number."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value < 0:
                print("  -> Please enter a non-negative number.")
                continue
            return value
        except ValueError:
            print("  -> Please enter a valid number.")


# ---------------------------------------------------------------------
# Welcome menu (register / login / exit)
# ---------------------------------------------------------------------

def welcome_menu(user_manager):
    while True:
        print_header("WELCOME TO MINI-AMAZON")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Select an option: ").strip()

        if choice == "1":
            username = input("Choose a username: ").strip()
            password = input("Choose a password (min 6 characters): ").strip()
            success, msg = user_manager.register(username, password)
            print(msg)

        elif choice == "2":
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            success, msg = user_manager.login(username, password)
            print(msg)
            if success:
                return username

        elif choice == "3":
            print("Goodbye!")
            sys.exit(0)

        else:
            print("Invalid option, please choose 1, 2, or 3.")


# ---------------------------------------------------------------------
# Store menu actions
# ---------------------------------------------------------------------

def browse_products(catalog):
    products = catalog.list_products()
    if not products:
        print("No products available right now.")
        return
    print(f"\n{'ID':<8}{'Name':<28}{'Price':<10}{'Stock':<6}")
    print("-" * 52)
    for p in products:
        print(f"{p['product_id']:<8}{p['name']:<28}${p['price']:<9}{p['stock']:<6}")


def search_products(catalog):
    keyword = input("Enter a search keyword: ").strip()
    results = catalog.search(keyword)
    if not results:
        print("No matching products found.")
        return
    print(f"\n{'ID':<8}{'Name':<28}{'Price':<10}{'Stock':<6}")
    print("-" * 52)
    for p in results:
        print(f"{p['product_id']:<8}{p['name']:<28}${p['price']:<9}{p['stock']:<6}")


def view_product_details(catalog):
    product_id = input("Enter product ID: ").strip()
    product = catalog.get_by_id(product_id)
    if not product:
        print("Product not found.")
        return
    print_header(product["name"])
    print(f"ID:    {product['product_id']}")
    print(f"Price: ${product['price']}")
    print(f"Stock: {product['stock']}")


def add_to_cart(cart_manager, catalog, username):
    product_id = input("Enter the product ID to add: ").strip()
    if catalog.get_by_id(product_id) is None:
        print("Product not found.")
        return
    quantity = get_int_input("Enter quantity: ")
    success, msg = cart_manager.add_item(username, product_id, quantity, catalog)
    print(msg)


def remove_from_cart(cart_manager, username):
    product_id = input("Enter the product ID to remove: ").strip()
    choice = input("Remove (a)ll of it, or (r)educe quantity? [a/r]: ").strip().lower()
    if choice == "r":
        quantity = get_int_input("How many to remove: ")
        success, msg = cart_manager.remove_item(username, product_id, quantity)
    else:
        success, msg = cart_manager.remove_item(username, product_id)
    print(msg)


def view_cart(cart_manager, catalog, username):
    line_items, total = cart_manager.view_cart(username, catalog)
    if not line_items:
        print("Your cart is empty.")
        return
    print(f"\n{'Name':<28}{'Qty':<6}{'Unit Price':<12}{'Subtotal':<10}")
    print("-" * 56)
    for item in line_items:
        print(f"{item['name']:<28}{item['quantity']:<6}"
              f"${item['unit_price']:<11}${item['subtotal']:<9.2f}")
    print("-" * 56)
    print(f"Total: ${total:.2f}")


def checkout(order_manager, cart_manager, catalog, username):
    order, msg = order_manager.create_order(username, cart_manager, catalog)
    print(msg)
    if order:
        print_header("ORDER RECEIPT")
        print(f"Order ID: {order['order_id']}")
        print(f"Date:     {order['timestamp']}")
        print(f"User:     {order['username']}")
        print("-" * 44)
        for item in order["items"]:
            line_total = item["qty"] * item["unit_price"]
            print(f"  {item['name']} x{item['qty']} @ ${item['unit_price']} = ${line_total:.2f}")
        print("-" * 44)
        print(f"Total: ${order['total']:.2f}")


def view_order_history(order_manager, username):
    history = order_manager.get_order_history(username)
    if not history:
        print("You have no previous orders.")
        return
    for order in history:
        print(f"\nOrder {order['order_id']}  |  {order['timestamp']}  |  Total: ${order['total']:.2f}")
        for item in order["items"]:
            print(f"   - {item['name']} x{item['qty']} @ ${item['unit_price']}")


# ---------------------------------------------------------------------
# Admin mode (bonus): add or update products
# ---------------------------------------------------------------------

def admin_add_product(catalog):
    print_header("ADD NEW PRODUCT")
    product_id = input("New product ID: ").strip()
    name = input("Product name: ").strip()
    price = get_float_input("Price: ")
    stock = get_int_input("Initial stock: ")
    success, msg = catalog.add_product(product_id, name, price, stock)
    print(msg)


def admin_update_product(catalog):
    print_header("UPDATE PRODUCT")
    product_id = input("Product ID to update: ").strip()
    product = catalog.get_by_id(product_id)
    if not product:
        print("Product not found.")
        return

    print(f"Current values -> Name: {product['name']}, Price: ${product['price']}, Stock: {product['stock']}")
    print("Leave a field blank to keep its current value.")

    name_raw = input("New name: ").strip()
    price_raw = input("New price: ").strip()
    stock_raw = input("New stock: ").strip()

    name = name_raw if name_raw else None

    price = None
    if price_raw:
        try:
            price = float(price_raw)
        except ValueError:
            print("Invalid price entered, keeping the current price.")

    stock = None
    if stock_raw:
        try:
            stock = int(stock_raw)
        except ValueError:
            print("Invalid stock entered, keeping the current stock.")

    success, msg = catalog.update_product(product_id, name=name, price=price, stock=stock)
    print(msg)


def admin_menu(catalog):
    while True:
        print_header("ADMIN PANEL")
        print("1. Add new product")
        print("2. Update existing product")
        print("3. View all products")
        print("4. Back to store menu")
        choice = input("Select an option: ").strip()

        if choice == "1":
            admin_add_product(catalog)
        elif choice == "2":
            admin_update_product(catalog)
        elif choice == "3":
            browse_products(catalog)
        elif choice == "4":
            return
        else:
            print("Invalid option, please choose a number from 1 to 4.")


# ---------------------------------------------------------------------
# Store menu (after login)
# ---------------------------------------------------------------------

def store_menu(username, catalog, cart_manager, order_manager, is_admin=False):
    while True:
        print_header(f"STORE MENU  ({username})")
        print("1. Browse products")
        print("2. Search products")
        print("3. View product details")
        print("4. Add item to cart")
        print("5. Remove item from cart")
        print("6. View cart")
        print("7. Checkout")
        print("8. View order history")
        if is_admin:
            print("9. Admin panel")
            print("10. Logout")
        else:
            print("9. Logout")
        choice = input("Select an option: ").strip()

        if choice == "1":
            browse_products(catalog)
        elif choice == "2":
            search_products(catalog)
        elif choice == "3":
            view_product_details(catalog)
        elif choice == "4":
            add_to_cart(cart_manager, catalog, username)
        elif choice == "5":
            remove_from_cart(cart_manager, username)
        elif choice == "6":
            view_cart(cart_manager, catalog, username)
        elif choice == "7":
            checkout(order_manager, cart_manager, catalog, username)
        elif choice == "8":
            view_order_history(order_manager, username)
        elif choice == "9" and is_admin:
            admin_menu(catalog)
        elif (choice == "9" and not is_admin) or (choice == "10" and is_admin):
            print(f"Logged out. See you soon, {username}!")
            return
        else:
            max_option = 10 if is_admin else 9
            print(f"Invalid option, please choose a number from 1 to {max_option}.")


# ---------------------------------------------------------------------
# Main program loop
# ---------------------------------------------------------------------

def main():
    user_manager = UserManager()
    catalog = ProductCatalog()
    cart_manager = CartManager()
    order_manager = OrderManager()

    while True:
        username = welcome_menu(user_manager)
        is_admin = user_manager.is_admin(username)
        store_menu(username, catalog, cart_manager, order_manager, is_admin=is_admin)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Goodbye!")
        sys.exit(0)
