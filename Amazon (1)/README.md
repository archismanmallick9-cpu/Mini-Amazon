# Mini-Amazon (Console Edition)

A simplified, console-based e-commerce system written in Python 3. Users can
register/login, browse and search a product catalog, manage a shopping cart,
and check out to place an order — all backed by persistent JSON files.

## How to run

Requires Python 3.7+ (standard library only, no external dependencies).

```bash
cd mini_amazon
python3 main.py
```

On first run, `data/products.json` is created automatically with a starter
catalog of 8 products. `data/users.json`, `data/carts.json`, and
`data/orders.json` are created empty and fill up as you use the app.

## Bonus extensions implemented (2 of 4)

1. **Password hashing** — each user gets a random salt; we store
   `sha256(salt + password)`, never the plain-text password.
2. **Admin mode** — a special account can add new products or update the
   price/stock/name of existing ones from an in-console Admin Panel.
   A default admin account is auto-created the very first time the app
   runs (see "Admin mode" below).

## Features implemented

**User system**
- Registration with a unique username and a minimum 6-character password
- Login with authentication
- Passwords are never stored in plain text — each user has a random salt,
  and `sha256(salt + password)` is stored instead (bonus: password hashing)
- Users persist across restarts (`data/users.json`)

**Admin mode (bonus)**
- On first run, before `data/users.json` exists, a default admin account is
  seeded automatically:
  - username: `admin`
  - password: `admin123`
  - (change this password after first login in a real deployment — it's
    only a bootstrap credential)
- Admin accounts see an extra "Admin panel" option in the Store Menu, with:
  - Add new product (ID, name, price, starting stock)
  - Update an existing product (name / price / stock — blank keeps the
    current value)
  - View all products
- Regular users registered through option 1 are never admins.

**Product catalog**
- List all products, case-insensitive keyword search, view product details
- Every add-to-cart action is checked against real-time stock
- Catalog persists across restarts (`data/products.json`)

**Cart system**
- Add items (quantity must be > 0 and not exceed available stock, accounting
  for what's already in the cart)
- Remove an item entirely or reduce its quantity
- View cart with product name, quantity, unit price, subtotal, and total
- Cart persists per user in a single `data/carts.json` file

**Checkout**
- Re-validates stock for every cart item before committing anything
- Deducts purchased quantities from product stock
- Generates a receipt (order ID, items, total, timestamp)
- Clears the cart and saves the order to `data/orders.json`
- Order history is viewable per user

**Menus**
- Welcome Menu: Register / Login / Exit
- Store Menu (after login): Browse / Search / View details / Add to cart /
  Remove from cart / View cart / Checkout / Order history / Logout
- All input is validated; invalid choices or non-numeric input are handled
  gracefully without crashing the program

## How data is stored

All data lives under `data/` as JSON files, read and written through a
shared `storage.py` helper (`load_json` / `save_json`):

| File               | Contents                                             |
|--------------------|-------------------------------------------------------|
| `data/users.json`    | `[{username, salt, password_hash}, ...]`             |
| `data/products.json` | `[{product_id, name, price, stock}, ...]`            |
| `data/carts.json`    | `{username: [{product_id, quantity}, ...], ...}`     |
| `data/orders.json`   | `[{order_id, username, items, total, timestamp}, ...]` |

## Project structure

```
mini_amazon/
├── main.py       # entry point, menus, CLI wiring
├── users.py      # UserManager: register/login/persistence
├── products.py   # ProductCatalog: list/search/stock
├── cart.py       # CartManager: add/remove/view per-user cart
├── orders.py     # OrderManager: checkout, receipts, history
├── storage.py    # generic JSON load/save helpers
├── data/         # JSON data files (created automatically)
└── README.md
```

## Known limitations

- Storage is flat JSON files, not a real database — fine for this scale,
  but there's no locking, so concurrent processes writing at the same time
  could race. SQLite is a natural next step (mentioned in the project spec
  as a future iteration).
- No password reset / account recovery flow.
- No admin mode to add/edit products from the console (would be a natural
  bonus extension).
- No discount codes or shipping cost calculation.
- Single-currency ($) pricing only, no currency formatting/locale handling.
