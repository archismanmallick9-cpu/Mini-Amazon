"""
cart.py
Manages each user's shopping cart. A single carts.json file maps
username -> list of {"product_id", "quantity"} entries.
"""

from storage import load_json, save_json

CARTS_FILE = "data/carts.json"


class CartManager:
    def __init__(self, filepath=CARTS_FILE):
        self.filepath = filepath
        self.carts = load_json(self.filepath, {})

    # ---------- internal helpers ----------

    def _save(self):
        save_json(self.filepath, self.carts)

    # ---------- public API ----------

    def get_cart(self, username):
        return self.carts.setdefault(username, [])

    def add_item(self, username, product_id, quantity, catalog):
        if quantity <= 0:
            return False, "Quantity must be greater than zero."

        product = catalog.get_by_id(product_id)
        if product is None:
            return False, "Product not found."

        cart = self.get_cart(username)
        already_in_cart = sum(i["quantity"] for i in cart if i["product_id"] == product_id)

        if already_in_cart + quantity > product["stock"]:
            available = product["stock"] - already_in_cart
            return False, f"Cannot add {quantity}. Only {max(available, 0)} more in stock."

        for item in cart:
            if item["product_id"] == product_id:
                item["quantity"] += quantity
                self._save()
                return True, f"Updated {product['name']} quantity in cart."

        cart.append({"product_id": product_id, "quantity": quantity})
        self._save()
        return True, f"Added {product['name']} to cart."

    def remove_item(self, username, product_id, quantity=None):
        cart = self.get_cart(username)
        for item in cart:
            if item["product_id"] == product_id:
                if quantity is None or quantity >= item["quantity"]:
                    cart.remove(item)
                    self._save()
                    return True, "Item removed from cart."
                else:
                    item["quantity"] -= quantity
                    self._save()
                    return True, "Item quantity reduced."
        return False, "That product is not in your cart."

    def view_cart(self, username, catalog):
        """Return (line_items, total) where each line item has full details."""
        cart = self.get_cart(username)
        line_items = []
        total = 0.0

        for item in cart:
            product = catalog.get_by_id(item["product_id"])
            if product is None:
                continue
            subtotal = product["price"] * item["quantity"]
            total += subtotal
            line_items.append({
                "product_id": product["product_id"],
                "name": product["name"],
                "quantity": item["quantity"],
                "unit_price": product["price"],
                "subtotal": subtotal,
            })

        return line_items, total

    def clear_cart(self, username):
        self.carts[username] = []
        self._save()
