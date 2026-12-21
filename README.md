# SDSF Exam Bill Portal — Examination Billing & Portal Architecture

This repository manages the automated examination billing and administrative/faculty portal workflows for the **School of Data Science and Forecasting (SDSF), Devi Ahilya Vishwavidyalaya, Indore**.

This project implements the Flask Blueprint backend, Jinja2 master-frame templating, role-based session authentication, and SSL-verified TiDB Cloud database layer for managing **Admin** and **Faculty** examination workflows.

> [!IMPORTANT]
> **LEGAL & EDUCATIONAL USE NOTICE:**
> Developers, students, and contributors are strictly requested to reference and use this project for **educational and learning purposes only**. Any unauthorized reproduction, unauthorized distribution, production tampering, or mischievous activity in the future is strictly prohibited and punishable under university disciplinary regulations and the **Information Technology Act, 2000**.
>
> **Developer Notice & Intellectual Property Rights:**
> This project serves strictly as an informational and architectural reference for authorized developers. This project, its source code, and its underlying database designs shall **not** be copied, replicated, redistributed, or reciprocated in any manner without prior authorization.
> **All Rights Reserved © SDSF - School of Data Science and Forecasting, Devi Ahilya Vishwavidyalaya (DAVV), Indore.**

---

**Lead Backend Developer :** Joyobrata Das ([@holycompile](https://github.com/holycompile))  
**UI frontend :** gemini!    
**Organization:** School of Data Science and Forecasting, Devi Ahilya Vishwavidyalaya, Indore    
**Project:** SDSF Exam Bill Portal  

---

## Project Architecture

```text
SDSF_Exam_Bill_Portal/
├── app.py                  # Flask entry point, dotenv loader, secret_key, Blueprint registration
├── routes/
│   ├── __init__.py         # Blueprints package marker
│   ├── admin.py            # Admin authentication, @login_required guard, dashboard & logout
│   └── faculty.py          # Faculty authentication & dashboard routes
├── databases/
│   ├── connections.py      # SSL-verified TiDB Cloud PyMySQL connection factory
│   ├── schema.sql          # Pure DDL table definitions (zero secrets)
│   └── queries.py          # Parameterized SQL query helpers
├── templates/
│   ├── master_frame.html   # Base layout (header, flex-1 main block, sticky footer)
│   ├── header.html         # Dynamic role-aware navigation bar
│   ├── footer.html         # Shared institutional footer
│   ├── landing_page.html   # Public portal landing view
│   ├── login.html          # Unified Admin & Faculty login forms
│   ├── admin_dashboard.html
│   └── faculty_dashboard.html
├── static/photo/           # Institutional logos (SDSF & DAVV)
├── .gitignore              # Excludes .env, .venv, __pycache__, local SQLite DBs
└── .env                    # Local credentials & SECRET_KEY (Git-ignored, never committed)
```

---

## Database Schema (`databases/schema.sql`)

The relational schema is maintained in [`databases/schema.sql`](databases/schema.sql) using pure DDL (`CREATE TABLE IF NOT EXISTS`) with zero embedded credentials:

* **`admin`** — Stores administrator accounts (`id`, `username`, `password`, `created_at`).
* **`faculty`** — Stores faculty accounts (`id`, `username`, `password`, `created_at`).

---

## Local Setup (Authorized Developers)

1. **Clone the repository and create a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install flask pymysql python-dotenv certifi
   ```

2. **Create a `.env` file in the project root** *(never commit this file — it is ignored by `.gitignore`)*:
   ```ini
   TIDB_HOST=<your-tidb-gateway-host>
   TIDB_PORT=4000
   TIDB_USER=<your-tidb-username>
   TIDB_PASS=<your-tidb-password>
   TIDB_DATABASE=<your-database-name>
   SECRET_KEY=<your-random-secret-key>
   ```

3. **Verify the TiDB Cloud connection:**
   ```powershell
   python -m databases.connections
   ```

4. **Run the Flask development server:**
   ```powershell
   python app.py
   ```

---

## Security Practices

* **Zero Secrets in Git:** All database credentials and `SECRET_KEY` values live strictly in `.env`, excluded via `.gitignore`.
* **SSL-Verified Database Connections:** [`databases/connections.py`](databases/connections.py) enforces `ssl_verify_cert=True` and `ssl_verify_identity=True` using `certifi`.
* **Parameterized SQL:** All queries in [`databases/queries.py`](databases/queries.py) use `%s` placeholders to prevent SQL injection.
* **Signed Sessions & Route Guards:** Authentication relies on Flask's HMAC-signed `session` and custom `@login_required` decorators.

---

## Maintainer

**Joyobrata Das**
M.Tech Artificial Intelligence and Data Science
School of Data Science and Forecasting (SDSF), Devi Ahilya Vishwavidyalaya (DAVV), Indore
