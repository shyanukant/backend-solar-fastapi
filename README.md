# Krtrim Solar Core - FastAPI Backend

Modern, high-performance backend for the Krtrim Solar Core platform, built with **FastAPI**, **SQLAlchemy (Async)**, and **PostgreSQL**.

## 🚀 Technology Stack
*   **Framework**: FastAPI (Python 3.10+)
*   **Database**: PostgreSQL
*   **ORM**: SQLAlchemy (Async + Alembic for migrations)
*   **Authentication**: OAuth2 with JWT (Role-Based Access Control)
*   **Validation**: Pydantic v2
*   **Services**: Email (SMTP/SES), WhatsApp (Twilio/Meta), Local File Storage

## 🛠️ Prerequisites
*   Python 3.10 or higher
*   PostgreSQL 14+ usually running on `localhost:5432`

## 📦 Installation

1.  **Clone the repository** (if not already done):
    ```bash
    git clone <repo-url>
    cd Krtrim-Solar-Core/backend
    ```

2.  **Create a Virtual Environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## ⚙️ Configuration

1.  Copy the example environment file:
    ```bash
    cp .env.example .env
    ```
2.  Edit `.env` and fill in your database credentials and secret keys:
    ```ini
    PROJECT_NAME="Krtrim Solar Core"
    POSTGRES_SERVER=localhost
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=yourpassword
    POSTGRES_DB=krtrim_solar
    
    SECRET_KEY=change_this_to_a_secure_random_string
    ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days
    ```

## 🗄️ Database Setup

1.  **Create the Database**:
    Make sure the database (e.g., `krtrim_solar`) exists in PostgreSQL.
    ```sql
    CREATE DATABASE krtrim_solar;
    ```

2.  **Run Migrations**:
    Initialize the schema using Alembic.
    ```bash
    alembic upgrade head
    ```

## ▶️ Running the Application

Start the development server with hot-reload:
```bash
uvicorn app.main:app --reload
```

*   **API URL**: `http://localhost:8000`
*   **Interactive Docs (Swagger UI)**: `http://localhost:8000/docs`
*   **ReDoc**: `http://localhost:8000/redoc`

## 📂 Project Structure

```
backend/
├── app/
│   ├── api/            # API Route Handlers (v1)
│   ├── core/           # Config, Security, Events
│   ├── db/             # Database Session & Base Models
│   ├── models/         # SQLAlchemy ORM Models
│   ├── schemas/        # Pydantic Schemas (Request/Response)
│   ├── services/       # Business Logic (Email, Notifications, File Uploads)
│   └── main.py         # App Entrypoint
├── alembic/            # Migration Scripts
├── .env                # Environment Secrets
├── requirements.txt    # Python Dependencies
└── README.md           # This file
```

## 🔐 User Roles & Permissions

The system supports 6 distinct user roles with strict permission scopes:
1.  **Administrator**: Full access to all resources.
2.  **Manager**: High-level operational access.
3.  **Area Manager**: Manages Cleaners and Projects within their City/State.
4.  **Sales Manager**: Manages Leads and Follow-ups.
5.  **Solar Vendor**: Bids on projects, uploads evidence, manages assigned work.
6.  **Solar Client**: Views project progress, books cleaning services, pays invoices.
7.  **Cleaner**: Views assigned visits, uploads completion proof.

## 🧪 Testing

Run endpoints directly via the **Swagger UI** (`/docs`). It provides a built-in client to test Authentication, File Uploads, and complex workflows.
