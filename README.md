# Storefront Management System

A full-stack marketplace application built with Django REST Framework and React. Sellers can list and manage products, buyers can browse, add to cart, and checkout.

## Features

- Register/login as either a Seller or Buyer, JWT-based auth
- Sellers can create, update, and delete their own products
- Buyers can browse products, search/filter by price, add to cart, checkout
- Order history for buyers
- Checkout automatically deducts stock

## Tech Stack

**Backend:** Python, Django, Django REST Framework, SimpleJWT, SQLite
**Frontend:** React, TypeScript, Tailwind CSS, Axios

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
copy .env.example .env

python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser   # optional

python manage.py runserver
```

Runs at `http://127.0.0.1:8000/`.

Run tests with `python manage.py test`.

### Frontend

```bash
cd frontend
npm install
npm start
```

Runs at `http://localhost:3000/`.

## Environment Variables

Copy `backend/.env.example` to `backend/.env`. The main ones:

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Debug mode, keep `True` for local dev |
| `DATABASE_URL` | Database connection string |
| `ALLOWED_HOSTS` | Allowed Django hosts |
| `CORS_ALLOWED_ORIGINS` | Frontend origins allowed to call the API |
| `ACCESS_TOKEN_LIFETIME_MINUTES` | JWT access token lifetime |
| `REFRESH_TOKEN_LIFETIME_DAYS` | JWT refresh token lifetime |

## Design Decisions

- Used a single custom `User` model with a `role` field (seller/buyer) instead of separate tables — simpler auth flow, permission checks are just `request.user.role`.
- JWT instead of session auth since frontend and backend run on separate origins.
- Cart is stored in the database, not just frontend state, so it survives a page refresh.
- Each `OrderItem` stores the price at the time of purchase (`price_at_purchase`), so past orders aren't affected if a seller changes their product price later.
- Checkout uses `select_for_update()` inside a transaction to prevent two buyers from checking out the last unit of a product at the same time.

## API Endpoints

**Auth & Users**
- `POST /api/users/register/` — register (public)
- `POST /api/auth/login/` — login, returns access + refresh tokens (public)
- `POST /api/auth/login/refresh/` — refresh access token (public)
- `GET /api/users/me/` — current user (authenticated)

**Products**
- `GET /api/products/` — list, supports `search`, `min_price`, `max_price`, `in_stock`, `seller` filters (public)
- `GET /api/products/{id}/` — detail (public)
- `POST /api/products/` — create (seller only)
- `PUT/PATCH /api/products/{id}/` — update (owner only)
- `DELETE /api/products/{id}/` — delete (owner only)

**Orders**
- `GET /api/orders/cart/` — view cart (buyer only)
- `POST /api/orders/cart/items/` — add to cart (buyer only)
- `DELETE /api/orders/cart/items/{id}/` — remove from cart (buyer only)
- `POST /api/orders/checkout/` — checkout (buyer only)
- `GET /api/orders/` — order history (buyer only)

## Database Design

ER diagram at `docs/er-diagram.png`. Main tables: User, Product, Cart, CartItem, Order, OrderItem.

## Testing

```bash
python manage.py test
```

Covers auth, product CRUD + ownership permissions, cart, checkout, and order history.

## Known Limitations

- Login doesn't persist after a page refresh yet
- No route protection on the frontend yet (any page is accessible regardless of role/login)
- Product edit/delete works on the backend but isn't wired up in the frontend yet

## CI

GitHub Actions runs `makemigrations --check` and the test suite on every push/PR.