# Krtrim Solar Core - API Documentation

## 📖 Overview

This document outlines the core workflows, data models, and business logic implemented in the FastAPI backend.

## 👥 User Roles & Hierarchy

| Role | Scope | Key Capabilities |
| :--- | :--- | :--- |
| **Administrator** | Global | User Management, Settings, Global Stats, Override all flows. |
| **Area Manager (AM)** | Regional (City/State) | Onboard Cleaners, Monitor Regional Projects, View Regional Revenue. |
| **Sales Manager (SM)** | Individual | Create/Convert Leads, Track Follow-ups, View Personal Conversion Rate. |
| **Vendor** | Assigned Projects | Bid on Projects, Purchase Coverage, Upload Execution Evidence. |
| **Client** | Personal | View Own Project, Book Cleaning, View Payment History. |
| **Cleaner** | Assigned Visits | View Daily Schedule, Mark Visits Complete (Photo Upload). |

---

## 🔄 Core Workflows

### 1. Solar Project Lifecycle
The core business flow for Solar Installations.
1.  **Creation**: Admin or Sales Manager creates a `Lead`, converts it to a `Project`. Or Admin creates `Project` directly.
2.  **Bidding**:
    *   `POST /bids/`: Vendors submit bids (Open or Sealed).
    *   `POST /bids/{id}/accept`: Client/Admin accepts a bid. Project Status -> `ASSIGNED`.
3.  **Execution (Steps)**:
    *   Project is created with predefined `ProcessSteps`.
    *   Vendor uploads evidence: `POST /steps/{id}/evidence`.
    *   Step Status -> `REVIEW`. Notification sent to Admin/Client.
4.  **Approval**:
    *   Client/Admin approves step: `PATCH /steps/{id}` (Status -> `APPROVED`).
    *   When all steps approved, Project Status -> `COMPLETED`.

### 2. Cleaning Services
Subscription-based panel cleaning service.
1.  **Booking**:
    *   Client books service: `POST /cleaning/book`.
    *   Supports `ONE_TIME`, `AMC_1YR` (4 visits), `AMC_6MO` (2 visits).
    *   Coupons validated via `POST /cleaning/coupon/validate`.
2.  **Assignment**:
    *   Visits are generated automatically.
    *   Admin assigns Cleaner to `CleaningVisit`.
3.  **Execution**:
    *   Cleaner views schedule: `GET /cleaning/my-visits`.
    *   Cleaner completes visit: `POST /cleaning/visits/{visit_id}/complete` (Uploads Photo).
    *   Notification sent to Client (`VISIT_COMPLETED`).

### 3. Lead Management (CRM)
For Sales Managers.
1.  **Capture**: `POST /leads/`.
2.  **Follow-up**: SM logs calls/meetings: `POST /leads/{id}/followups`.
3.  **Tracking**: `GET /stats/sm-dashboard` warns about leads inactive for >3 days.
4.  **Conversion**: `POST /leads/{id}/convert`. Mark as converted, attributes success to SM.

---

## 📡 Notification System
The backend features a centralized notification service (`NotificationService`).
It triggers alerts across **3 Channels**: Database (In-App), Email (Mock/SMTP), WhatsApp (Mock/Twilio).

**Trigger Events:**
*   `PROJECT_UPDATE`: Vendor assigned to project.
*   `BID_ACCEPTED`: Vendor bid accepted.
*   `STEP_SUBMITTED`: Vendor uploaded evidence (Alerts Admin).
*   `STEP_APPROVED` / `STEP_REJECTED`: Client reviewed evidence (Alerts Vendor).
*   `CLEANING_BOOKED`: Booking confirmation.
*   `VISIT_COMPLETED`: Cleaner finished work (Alerts Client).
*   `LEAD_CONVERTED`: Lead closed (Alerts Admin).

---

## 📊 Analytics & Leaderboards

### Area Manager Dashboard (`/stats/am-dashboard`)
*   **Financials**: Revenue, Costs, Profit, Outstanding Balance for projects in AM's region.
*   **Operations**: Total Projects, Lead Counts.

### Team Leaderboard (`/stats/leaderboard`)
*   Compares Area Managers based on:
    *   Total Profit generated.
    *   Number of Projects.
    *   Team Size (Sales Managers).

---

## 📁 File Structure & Storage
Files (profile photos, step evidence, cleaner proofs) are stored locally in `backend/static/uploads/`.
*   **Endpoints**: `POST /steps/{id}/evidence`, `POST /users/cleaner-onboarding`, `POST /cleaning/visits/complete` use `UploadFile`.
*   **Service**: `app.core.files.FileService` handles safe saving and naming.

## 🔒 Security
*   **Password Hashing**: Bcrypt.
*   **Tokens**: JWT (JSON Web Tokens) with expiration.
*   **Middleware**: `CORSMiddleware` configured for Frontend integration.
