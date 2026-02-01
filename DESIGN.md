# 🏗️ ASCEND - System Design Document

**Version:** 1.0 (Final Release)
**Date:** February 1, 2026
**Status:** Production Ready

---

## 1. 🎯 System Overview

**ASCEND** (Alumni-Student Career ENgagement Dashboard) is a comprehensive mentorship platform designed to bridge the gap between college students and alumni. It facilitates asynchronous Q&A, job referrals, and career guidance through a structured, trust-based system.

### 1.1 Core Value Proposition
- **For Students:** Direct access to verified alumni at top companies for guidance and referrals.
- **For Alumni:** A structured, low-friction way to give back, earn reputation (Trust Score), and build a personal brand.
- **For Colleges:** Enhanced placement rates and stronger alumni networks.

---

## 2. 🏛️ System Architecture

ASCEND follows a **Monolithic MVC (Model-View-Controller)** architecture pattern, leveraging Flask's blueprint system for modularity.

### 2.1 Technology Stack
- **Frontend:** HTML5, CSS3 (Custom Design System), JavaScript (Vanilla), Jinja2 Templating
- **Backend:** Python 3.10+, Flask
- **Database:** SQLite (Dev) / PostgreSQL (Prod), SQLAlchemy ORM
- **Migrations:** Flask-Migrate (Alembic)
- **Authentication:** Flask-Login
- **Testing:** Pytest

### 2.2 High-Level Architecture Diagram
```mermaid
graph TD
    User[User Client] <-->|HTTPS| LB[Load Balancer / Web Server]
    LB <-->|WSGI| App[Flask Application]
    
    subgraph "Application Layer"
        App --> Auth[Auth Module]
        App --> Main[Main Module]
        App --> Admin[Admin Module]
        
        Auth --> Models
        Main --> Models
        Admin --> Models
        
        Main --> Logic[Core Logic]
        Logic --> Queue[Queue Manager]
        Logic --> Match[Mentor Matcher]
        Logic --> Trust[Trust Calculator]
    end
    
    subgraph "Data Layer"
        Models <--> DB[(Database)]
    end
```

---

## 3. 💾 Database Design

The database uses a relational model with 8 core entities.

### 3.1 Entity Relationship Diagram (ERD) description

1.  **User**: Central authentication entity.
    *   `id`, `name`, `email`, `password_hash`, `role` ('student', 'alumni', 'admin')
2.  **Student**: Profile for student users.
    *   `id`, `user_id` (FK), `batch_year`, `branch`, `skills`
3.  **Alumni (Mentor)**: Profile for mentors.
    *   `id`, `user_id` (FK), `current_company_id` (FK), `trust_score`, `is_verified`
4.  **Company**: Master list of companies.
    *   `id`, `name`, `industry`
5.  **Question**: Queries posted by students.
    *   `id`, `student_id` (FK), `company_id` (FK), `body`, `urgency`, `status`
6.  **Response**: Answers provided by mentors.
    *   `id`, `question_id` (FK), `mentor_id` (FK), `body`, `created_at`
7.  **Feedback**: Ratings given by students to responses.
    *   `id`, `response_id` (FK), `rating`, `outcome` (Helpful/Interview/Referral)
8.  **Referral**: Job referral requests.
    *   `id`, `student_id` (FK), `mentor_id` (FK), `status`, `resume_link`

---

## 4. 🧠 Core Algorithms & Logic

### 4.1 Intelligent Mentor Matching (`matching.py`)
Assigns the best available mentor to a question based on:
1.  **Company Match:** Must match the target company.
2.  **Verification:** Only verified alumni.
3.  **Availability:** Must have `accepting_questions=True`.
4.  **Load Balancing:** Prefers mentors with fewer pending questions.
5.  **Trust Score:** Tie-breaker favors higher-rated mentors.

### 4.2 FIFO & Priority Queue (`queue_manager.py`)
Manages question distribution:
- **Standard:** Company-specific `deque` (FIFO - First In, First Out).
- **Urgent:** `heapq` Priority Queue for "High Urgency" questions.
- **Fairness:** Ensures no mentor is overwhelmed (Load Balancing).

### 4.3 Trust Score System (`trust_calculator.py`)
Gamified reputation engine:
- **Range:** 0 to 100 (Starts at 50).
- **Scoring:**
    - `+5` Helpful Answer
    - `+10` Interview Secured
    - `+15` Referral Granted
    - `-3` Unhelpful Answer
    - `-2` Unanswered Question (>7 days)
- **Badges:** 🥇 Gold (75+), 🥈 Silver (50-74), 🥉 Bronze (<50).

---

## 5. 👤 User Roles & Workflows

### 5.1 Student Workflow
1.  **Sign Up/Login** → Redirect to `StudentDashboard`.
2.  **Browse Companies** → View Company Mentors.
3.  **Action:**
    -   *Ask Question:* Select category, urgency → Added to Queue.
    -   *Request Referral:* Fill details → Sent to Mentor.
4.  **Receive Answer** → Notification → View Answer.
5.  **Provide Feedback** → Updates Mentor's Trust Score.

### 5.2 Mentor Workflow
1.  **Login** → `MentorDashboard` (stats, trust score).
2.  **View Queue** → See questions assigned by Algorithm.
3.  **Answer Question** → Submit Markdown response.
4.  **Referrals** → View requests → Approve/Reject.
5.  **Toggle Availability** → Go offline/online.

### 5.3 Admin Workflow
1.  **Login** → `AdminDashboard`.
2.  **Verify Alumni** → Review profiles → Approve verification.
3.  **Monitor Health** → View system stats (User count, Engagement).
4.  **Moderation** → Revoke access if necessary.

---

## 6. 🛡️ Security & Scalability

### 6.1 Security Measures
-   **Password Hashing:** `werkzeug.security` (PBKDF2/SHA256).
-   **Session Management:** `Flask-Login` with secure cookies.
-   **CSRF Protection:** `Flask-WTF` on all forms.
-   **Role-Based Access Control (RBAC):** Decorators (`@login_required`, role checks).
-   **Input Sanitization:** Jinja2 auto-escaping.

### 6.2 Scalability Considerations
-   **Stateless Backend:** Flask app can be horizontally scaled behind a load balancer.
-   **Database:** PostgreSQL (Prod) supports optimization/sharding.
-   **Queue:** In-memory queue can be replaced with Redis/Celery for distributed processing.

---

## 7. 📂 Project Structure

```
ASCEND/
├── app/
│   ├── routes/          # Blueprints (main, auth, admin)
│   ├── templates/       # Jinja2 HTML files
│   ├── static/          # CSS, JS, Images
│   ├── models.py        # Database Schema
│   ├── matchng.py       # Matching Algorithm
│   ├── queue_manager.py # Queue Logic
│   └── trust_calc.py    # Scoring Logic
├── migrations/          # DB Migrations
├── tests/               # Unit & Integration Tests
├── config.py            # App Config
└── run.py               # Entry Point
```

---
**End of Design Document**
