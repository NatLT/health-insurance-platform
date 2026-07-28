# Health Insurance Platform

A health insurance management platform built with Python/Flask, React and PostgreSQL. The project models the core financial flows of a health insurance product: subscription billing, pro-rata invoice generation, and claims reimbursement.

---

## Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10 · Flask · SQLAlchemy · Flask-Migrate |
| Frontend | React 18 · Vite |
| Database | PostgreSQL 16 |
| Tests | pytest · pytest-flask · factory-boy |
| Infrastructure | Docker · Docker Compose |

---

## Core domain

### Billing engine

Invoices are calculated per subscription, per billing period (calendar month). Each member's contribution is weighted by a **pro-rata factor** based on how many days they were active during the period:

```
prorate_factor = active_days / days_in_period
member_amount  = price_per_member × prorate_factor
invoice_total  = Σ member_amount  (all active members)
```

Edge cases handled:
- Member joins mid-month → billed only for days from join date to end of period
- Member leaves mid-month → billed only for days from start of period to leave date
- Member entirely outside the period → excluded (factor = 0)
- Leap year February → handled via `calendar.monthrange`
- Idempotent billing cycle → skips subscriptions already invoiced for the period

### Claims reimbursement

Claims follow a state machine: `pending → approved → reimbursed` (or `rejected`).

Reimbursement is computed from the plan's coverage rates per category:

```
amount_reimbursed = amount_claimed × coverage_rate(category)
```

Coverage categories: `general`, `specialist`, `dental`, `optical`, `pharmacy`, `hospital`.

### Plans

Each plan defines a monthly price per member and coverage rates per category. Example:

| Plan | Price/member | General | Specialist | Dental | Optical |
|---|---|---|---|---|---|
| Essential | €30 | 70% | 80% | 50% | 60% |
| Advanced | €55 | 80% | 90% | 70% | 75% |
| Premium | €90 | 100% | 100% | 90% | 90% |

---

## Project structure

```
health-insurance-platform/
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy models
│   │   │   ├── company.py
│   │   │   ├── plan.py
│   │   │   ├── subscription.py
│   │   │   ├── member.py
│   │   │   ├── invoice.py   # Invoice + InvoiceLineItem
│   │   │   └── claim.py
│   │   ├── routes/          # Flask Blueprints (one per resource)
│   │   └── services/
│   │       ├── billing.py   # BillingEngine — pro-rata, invoice generation, billing cycle
│   │       └── claims.py    # ClaimsService — submit, approve, reject, reimburse
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_billing.py  # Unit + integration tests for BillingEngine
│   │   └── test_claims.py   # Unit + integration tests for ClaimsService
│   ├── seed.py              # Sample data (companies, plans, members, subscriptions)
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/           # Dashboard, Invoices, Claims, Plans, Companies, CompanyDetail
│       └── components/
└── docker-compose.yml
```

---

## Getting started

**Prerequisites:** Docker and Docker Compose.

```bash
git clone https://github.com/NatLT/health-insurance-platform.git
cd health-insurance-platform
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API | http://localhost:5000 |

**Seed sample data** (optional, after containers are up):

```bash
docker compose exec backend python seed.py
```

---

## API reference

### Invoices

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/invoices` | List all invoices |
| `GET` | `/api/invoices/:id` | Get invoice with line items |
| `POST` | `/api/invoices/generate` | Generate invoice for a subscription + month |
| `POST` | `/api/invoices/run-billing-cycle` | Generate invoices for all active subscriptions |
| `PATCH` | `/api/invoices/:id/mark-paid` | Mark invoice as paid |
| `PATCH` | `/api/invoices/:id/void` | Void an invoice |

**Generate invoice — example request:**
```json
POST /api/invoices/generate
{
  "subscription_id": 1,
  "year": 2026,
  "month": 7
}
```

### Claims

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/claims` | List all claims |
| `POST` | `/api/claims` | Submit a new claim |
| `PATCH` | `/api/claims/:id/approve` | Approve and compute reimbursement |
| `PATCH` | `/api/claims/:id/reject` | Reject with a reason |
| `PATCH` | `/api/claims/:id/reimburse` | Mark as reimbursed (payment sent) |

**Submit claim — example request:**
```json
POST /api/claims
{
  "member_id": 1,
  "category": "dental",
  "amount": 200.00,
  "description": "Crown replacement"
}
```

### Other resources

`GET/POST /api/companies` · `GET/POST /api/plans` · `GET/POST /api/subscriptions` · `GET/POST /api/members`

---

## Running tests

```bash
docker compose exec backend pytest -v
```

Or locally (requires a running PostgreSQL instance):

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

Test coverage includes:
- Pro-rata factor calculation (full period, mid-join, early-leave, single day, outside period, leap year)
- Invoice generation (correct totals, line item amounts, idempotent billing cycle)
- Claims state machine (submit, approve, reject, reimburse, invalid transitions)
