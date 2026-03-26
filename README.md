# E-Commerce Backend API

A scalable backend-only e-commerce system built with **FastAPI**, **MySQL**, and **SQLAlchemy** (async).

## Architecture

```
app/
├── api/v1/routes/    # REST endpoints
├── core/             # Config, security (JWT, bcrypt)
├── db/               # SQLAlchemy engine & session
├── models/           # ORM models
├── repositories/     # Database access layer
├── schemas/          # Pydantic request/response models
├── services/         # Business logic
└── main.py           # App entry point
```

## Quick Start

### Docker (recommended)

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`.

### Local Development

1. Start a MySQL instance and create the database:
   ```sql
   CREATE DATABASE ecommerce_db;
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env` (update DB_HOST to `localhost` if running locally).

4. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Seed sample data:
   ```bash
   python -m scripts.seed
   ```

## API Documentation

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## API Endpoints

| Method | Endpoint                          | Auth     | Description              |
|--------|-----------------------------------|----------|--------------------------|
| POST   | `/api/v1/auth/register`           | —        | Register a new user      |
| POST   | `/api/v1/auth/login`              | —        | Login, get JWT token     |
| GET    | `/api/v1/users/me`                | User     | Current user profile     |
| GET    | `/api/v1/categories`              | —        | List categories          |
| POST   | `/api/v1/categories`              | Admin    | Create category          |
| PUT    | `/api/v1/categories/{id}`         | Admin    | Update category          |
| DELETE | `/api/v1/categories/{id}`         | Admin    | Delete category          |
| GET    | `/api/v1/products`                | —        | List/filter products     |
| GET    | `/api/v1/products/{id}`           | —        | Get product detail       |
| POST   | `/api/v1/products`                | Admin    | Create product           |
| PUT    | `/api/v1/products/{id}`           | Admin    | Update product           |
| DELETE | `/api/v1/products/{id}`           | Admin    | Delete product           |
| GET    | `/api/v1/cart`                    | User     | View cart                |
| POST   | `/api/v1/cart`                    | User     | Add item to cart         |
| PUT    | `/api/v1/cart/{product_id}`       | User     | Update cart item qty     |
| DELETE | `/api/v1/cart/{product_id}`       | User     | Remove item from cart    |
| POST   | `/api/v1/orders`                  | User     | Place order from cart    |
| GET    | `/api/v1/orders`                  | User     | My order history         |
| GET    | `/api/v1/orders/{id}`             | User     | Get order detail         |
| GET    | `/api/v1/orders/all`              | Admin    | All orders               |
| PUT    | `/api/v1/orders/{id}/status`      | Admin    | Update order status      |

### Filtering & Pagination

Products support query params: `page`, `size`, `category_id`, `min_price`, `max_price`, `search`.

## Testing

```bash
pip install -r requirements.txt
pytest
```

Tests use SQLite in-memory — no MySQL required.

## Sample Credentials (after seeding)

| Role     | Email                | Password     |
|----------|----------------------|--------------|
| Admin    | admin@example.com    | admin123     |
| Customer | customer@example.com | customer123  |
