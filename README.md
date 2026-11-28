# Banking Management REST API

A RESTful banking backend application developed using Python, Django, Django REST Framework, and MySQL. The application provides APIs for user authentication, bank account management, deposits, withdrawals, money transfers, beneficiary management, transaction history, and account statements.

## Technology Stack

- Python 3.10
- Django 5.2
- Django REST Framework
- MySQL
- PyMySQL
- Django REST Framework Simple JWT
- DRF Spectacular
- django-filter
- django-environ
- django-cors-headers
- Pytest
- Git and GitHub

## Project Features

### 1. User Authentication
- Custom user model with email-based authentication.
- User registration.
- JWT access and refresh token authentication.
- Authenticated user profile retrieval.

### 2. Bank Account Management
- Create savings and current accounts.
- Automatically generate unique account numbers.
- View user-specific bank accounts.
- Retrieve individual account details.
- Account status management.
- Initialize accounts with a zero balance.

### 3. Deposit and Withdrawal
- Deposit money into active bank accounts.
- Withdraw money from active bank accounts.
- Validate transaction amounts.
- Prevent withdrawals with insufficient balance.
- Automatically update account balances.
- Maintain transaction records.

### 4. Money Transfer
- Transfer funds between bank accounts.
- Validate sender and receiver accounts.
- Verify account ownership.
- Prevent transfers to the same account.
- Check available balance.
- Maintain debit and credit transaction records.
- Use database transactions and row-level locking.

### 5. Beneficiary Management
- Add beneficiaries using bank account numbers.
- Retrieve saved beneficiaries.
- Update beneficiary details.
- Delete beneficiaries.
- Prevent duplicate beneficiary entries.
- Prevent users from adding their own accounts.

### 6. Transaction History
- Retrieve transaction history.
- View individual transaction details.
- Retrieve account-specific transaction history.
- Filter transactions by date and transaction type.
- Search transaction references and descriptions.
- Sort transactions by date and amount.
- Pagination support.

### 7. Account Statements and Reports
- Generate account statements for a selected date range.
- Calculate opening and closing balances.
- Display transaction credits and debits.
- Calculate deposit and withdrawal totals.
- Calculate incoming and outgoing transfers.
- Generate monthly account summaries.
- Download account statements in CSV format.

### 8. API Documentation
- OpenAPI schema generation.
- Interactive Swagger UI.
- ReDoc API documentation.
- JWT authentication support in Swagger.

### 9. Security and Validation
- JWT authentication.
- Custom account ownership permissions.
- API rate limiting and throttling.
- Environment variable configuration.
- CORS configuration.
- Input validation.
- Secure error handling.
- Database transaction management.

### 10. Automated Testing
- Pytest and pytest-django integration.
- Authentication API tests.
- Deposit and withdrawal tests.
- Money transfer tests.
- Beneficiary API tests.
- Account statement calculation tests.

## Project Structure

```text
BankingManagementAPI/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── users/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
│
├── banking/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
│
├── transactions/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── filters.py
│   ├── pagination.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
│
├── beneficiaries/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
│
├── manage.py
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or above
- MySQL Server
- Git
- Postman

### 1. Clone the Repository

```bash
git clone https://github.com/mathi-yazhagan/BankingManagementAPI.git

cd BankingManagementAPI
```

### 2. Create a Virtual Environment

```bash
python -m venv env
```

Activate the environment on Windows:

```powershell
.\env\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create MySQL Database

Execute the following SQL query in MySQL Workbench:

```sql
CREATE DATABASE banking_management
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=banking_management
DB_USER=root
DB_PASSWORD=your-mysql-password
DB_HOST=localhost
DB_PORT=3306
```

Replace the placeholder values with your local configuration.

Do not commit your actual `.env` file to GitHub.

### 6. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create Superuser

```bash
python manage.py createsuperuser
```

### 8. Run Development Server

```bash
python manage.py runserver
```

The application will run at:

`http://127.0.0.1:8000/`

## API Endpoints

All protected endpoints require JWT authentication.

### Authentication APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a new user |
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/auth/profile/` | Retrieve user profile |

### Banking APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/banking/accounts/` | Create bank account |
| GET | `/api/banking/accounts/` | List user accounts |
| GET | `/api/banking/accounts/{id}/` | Retrieve account details |
| GET | `/api/banking/accounts/{account_number}/statement/` | Generate account statement |
| GET | `/api/banking/accounts/{account_number}/summary/` | Generate monthly summary |
| GET | `/api/banking/accounts/{account_number}/statement/csv/` | Download CSV statement |

### Transaction APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/transactions/deposit/` | Deposit money |
| POST | `/api/transactions/withdraw/` | Withdraw money |
| POST | `/api/transactions/transfer/` | Transfer money |
| POST | `/api/transactions/transfer/beneficiary/` | Transfer using saved beneficiary |
| GET | `/api/transactions/` | Retrieve transaction history |
| GET | `/api/transactions/{id}/` | Retrieve transaction details |
| GET | `/api/transactions/accounts/{account_number}/` | Account transaction history |

### Beneficiary APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/beneficiaries/` | Add beneficiary |
| GET | `/api/beneficiaries/` | List beneficiaries |
| GET | `/api/beneficiaries/{id}/` | Retrieve beneficiary |
| PUT | `/api/beneficiaries/{id}/` | Update beneficiary |
| PATCH | `/api/beneficiaries/{id}/` | Partially update beneficiary |
| DELETE | `/api/beneficiaries/{id}/` | Delete beneficiary |

## JWT Authentication

The project uses Django REST Framework Simple JWT for authentication.

### Login Request

**Endpoint:**

```http
POST /api/auth/token/
```

**Request Body:**

```json
{
    "email": "user@example.com",
    "password": "YourPassword123"
}
```

The API returns access and refresh tokens.

For protected endpoints, include the access token in the request header:

```http
Authorization: Bearer <your-access-token>
```

## Example API Requests

### Create Bank Account

```http
POST /api/banking/accounts/
```

```json
{
    "account_type": "SAVINGS"
}
```

### Deposit Money

```http
POST /api/transactions/deposit/
```

```json
{
    "account_number": "123456789012",
    "amount": "5000.00",
    "description": "Initial deposit"
}
```

### Transfer Money

```http
POST /api/transactions/transfer/
```

```json
{
    "from_account_number": "123456789012",
    "to_account_number": "987654321098",
    "amount": "1000.00",
    "description": "Personal transfer"
}
```

These examples assume the relevant accounts exist, are active, and the authenticated user owns the sending account.

## API Documentation

Interactive API documentation is provided using DRF Spectacular.

| Documentation | URL |
|---|---|
| Swagger UI | `http://127.0.0.1:8000/api/docs/` |
| ReDoc | `http://127.0.0.1:8000/api/redoc/` |
| OpenAPI Schema | `http://127.0.0.1:8000/api/schema/` |

## Automated Testing

The project uses Pytest and pytest-django.

Run all tests:

```bash
pytest
```

Run tests for individual applications:

```bash
pytest users/tests/
pytest banking/tests/
pytest transactions/tests/
pytest beneficiaries/tests/
```

Run tests with detailed output:

```bash
pytest -v
```
