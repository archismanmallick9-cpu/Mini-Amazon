"""
products.py
Manages the product catalog: listing, searching, and stock control.
Data is persisted to products.json.
"""

from storage import load_json, save_json

PRODUCTS_FILE = "data/products.json"

DEFAULT_PRODUCTS = [
    {"product_id": "P1001", "name": "USB-C Cable", "price": 9.99, "stock": 30},
    {"product_id": "P1002", "name": "Wireless Mouse", "price": 19.99, "stock": 15},
    {"product_id": "P1003", "name": "Mechanical Keyboard", "price": 59.99, "stock": 8},
    {"product_id": "P1004", "name": "27-inch Monitor", "price": 179.99, "stock": 5},
    {"product_id": "P1005", "name": "Laptop Stand", "price": 24.99, "stock": 20},
    {"product_id": "P1006", "name": "Noise Cancelling Headphones", "price": 89.99, "stock": 12},
    {"product_id": "P1007", "name": "Webcam 1080p", "price": 34.99, "stock": 18},
    {"product_id": "P1008", "name": "Portable SSD 1TB", "price": 99.99, "stock": 10},
]


class ProductCatalog:
    def __init__(self, filepath=PRODUCTS_FILE):
        self.filepath = filepath
        self.products = load_json(self.filepath, DEFAULT_PRODUCTS)

    # ---------- read operations ----------

    def list_products(self):
        return self.products

    def search(self, keyword):
        keyword = (keyword or "").strip().lower()
        if not keyword:
            return []
        return [p for p in self.products if keyword in p["name"].lower()]

    def get_by_id(self, product_id):
        for p in self.products:
            if p["product_id"] == product_id:
                return p
        return None

    # ---------- stock operations ----------

    def validate_stock(self, product_id, quantity):
        """Check whether `quantity` units of product_id are available."""
        product = self.get_by_id(product_id)
        if product is None:
            return False
        return 0 < quantity <= product["stock"]

    def deduct_stock(self, product_id, quantity):
        product = self.get_by_id(product_id)
        if product is None or quantity > product["stock"]:
            return False
        product["stock"] -= quantity
        self.save()
        return True

    def save(self):
        save_json(self.filepath, self.products)

    # ---------- admin operations (bonus: admin mode) ----------

    def add_product(self, product_id, name, price, stock):
        product_id = (product_id or "").strip()
        name = (name or "").strip()

        if not product_id:
            return False, "Product ID cannot be empty."
        if self.get_by_id(product_id) is not None:
            return False, f"Product ID '{product_id}' already exists."
        if not name:
            return False, "Product name cannot be empty."
        if price < 0:
            return False, "Price cannot be negative."
        if stock < 0:
            return False, "Stock cannot be negative."

        self.products.append({
            "product_id": product_id,
            "name": name,
            "price": price,
            "stock": stock,
        })
        self.save()
        return True, f"Product '{name}' added."

    def update_product(self, product_id, name=None, price=None, stock=None):
        product = self.get_by_id(product_id)
        if product is None:
            return False, "Product not found."

        if name is not None and name.strip():
            product["name"] = name.strip()
        if price is not None:
            if price < 0:
                return False, "Price cannot be negative."
            product["price"] = price
        if stock is not None:
            if stock < 0:
                return False, "Stock cannot be negative."
            product["stock"] = stock

        self.save()
        return True, f"Product '{product['name']}' updated."
