# E-Commerce REST API — Django REST Framework

A production-ready e-commerce backend with JWT auth, product catalog, cart, and order management.

## 🏗 Project Structure

```
ecommerce_api/
├── users/        → Custom User model, JWT auth, profile
├── products/     → Categories, Products, Reviews
├── cart/         → Cart & CartItem management
├── orders/       → Order placement, tracking, cancellation
```

## ⚙️ Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## 🔑 API Endpoints

### Auth (`/api/auth/`)
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/register/` | Public | Register buyer or seller |
| POST | `/login/` | Public | Get JWT tokens |
| POST | `/token/refresh/` | Public | Refresh access token |
| GET/PATCH | `/profile/` | Auth | View/update profile |

### Products (`/api/products/`)
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/` | Public | List products (filter, search, paginate) |
| POST | `/` | Seller | Create product |
| GET | `/{slug}/` | Public | Product detail + reviews |
| PUT/PATCH | `/{slug}/` | Owner | Update product |
| DELETE | `/{slug}/` | Owner | Delete product |
| POST | `/{slug}/review/` | Auth | Add a review |
| GET | `/my_products/` | Auth | Seller's own products |
| GET/POST | `/categories/` | Auth | List/create categories |

### Cart (`/api/cart/`)
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/` | Auth | View cart with totals |
| POST | `/` | Auth | Add item to cart |
| DELETE | `/` | Auth | Clear entire cart |
| PATCH | `/items/{id}/` | Auth | Update item quantity |
| DELETE | `/items/{id}/` | Auth | Remove item |

### Orders (`/api/orders/`)
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/` | Auth | List user's orders |
| POST | `/place/` | Auth | Place order from cart |
| GET | `/{id}/` | Auth | Order detail |
| POST | `/{id}/cancel/` | Auth | Cancel pending order |
| PATCH | `/{id}/update-status/` | Admin | Update order status |

## 🔍 Product Filtering & Search

```
GET /api/products/?search=laptop
GET /api/products/?category=electronics&min_price=5000&max_price=50000
GET /api/products/?in_stock=true&ordering=-price
GET /api/products/?page=2
```

## 📦 Key Design Decisions

- **Custom User model** (`is_seller` flag) — buyers and sellers in one model
- **JWT Auth** — stateless, access token (1 day) + refresh token (7 days)
- **Price snapshot on order** — `product_name` and `product_price` copied at checkout
- **Atomic order placement** — stock deducted + cart cleared in one DB transaction
- **select_related/prefetch_related** — N+1 queries avoided on all list views
- **Seller permission** — only the product owner can edit/delete their listings

## 📝 Sample Request — Place Order

```json
POST /api/orders/place/
Authorization: Bearer <token>

{
  "shipping_address": "42, Anna Nagar, Chennai - 600040",
  "payment_method": "UPI",
  "notes": "Leave at door"
}
```
