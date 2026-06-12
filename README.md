# Django Admin Product Dashboard

A Django admin-based inventory management dashboard with custom views, row-level permissions, and admin actions.

## Features
- `Product`, `StockAudit`, and `Profile` models
- Custom admin list layout with stock status badge
- Editable `stock` field in the list view
- `mark_clearance` admin action with atomic price updates and audit logs
- Custom admin dashboard at `/admin/inventory/dashboard/`
- Row-level edit permissions for staff users via `Profile.managed_category`
- Read-only `StockAudit` inline on the Product change page
- Database seeding on container startup

## Setup
1. Copy `.env.example` to `.env` and update values.
2. Build and start containers:

```bash
docker-compose up --build
```

3. Open the admin:

- http://localhost:8000/admin/

## Default seeded credentials
- Superuser: `admin` / `AdminPass123!`
- Electronics staff: `electronics_staff` / `ElectroPass123!`
- Books staff: `books_staff` / `BooksPass123!`

## Tests
Run tests locally with:

```bash
python -m pip install -r requirements.txt
python manage.py test inventory
```

## Environment variables
Documented in `.env.example`.
