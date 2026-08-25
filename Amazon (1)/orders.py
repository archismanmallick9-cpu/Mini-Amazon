"""
orders.py
Handles checkout: re-validates stock, deducts it, builds a receipt,
saves the order to orders.json, and clears the user's cart.
"""

import datetime

from storage import load_json, save_json

ORDERS_FILE = "data/orders.json"


class OrderManager:
    def __init__(self, filepath=ORDERS_FILE):
        self.filepath = filepath
        self.orders = load_json(self.filepath, [])

    def _generate_order_id(self):
        return f"O{len(self.orders) + 1:04d}"

    def _save(self):
        save_json(self.filepath, self.orders)

    def create_order(self, username, cart_manager, catalog):
        cart = cart_manager.get_cart(username)
        if not cart:
            return None, "Your cart is empty."

        # Step 1: re-validate stock for every item before touching anything
        for item in cart:
            product = catalog.get_by_id(item["product_id"])
            if product is None:
                return None, f"Product {item['product_id']} no longer exists."
            if item["quantity"] > product["stock"]:
                return None, f"Not enough stock for {product['name']} anymore."

        # Step 2: deduct stock and build the receipt
        items = []
        total = 0.0
        for item in cart:
            product = catalog.get_by_id(item["product_id"])
            qty = item["quantity"]
            unit_price = product["price"]
            total += unit_price * qty
            items.append({
                "product_id": product["product_id"],
                "name": product["name"],
                "qty": qty,
                "unit_price": unit_price,
            })
            catalog.deduct_stock(product["product_id"], qty)

        order = {
            "order_id": self._generate_order_id(),
            "username": username,
            "items": items,
            "total": round(total, 2),
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Step 3 & 4: save order, clear cart
        self.orders.append(order)
        self._save()
        cart_manager.clear_cart(username)

        return order, "Order placed successfully!"

    def get_order_history(self, username):
        return [o for o in self.orders if o["username"] == username]
