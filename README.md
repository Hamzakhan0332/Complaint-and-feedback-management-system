# Complaint & Feedback Management System (CFMS)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Vanilla JS](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black)]()

A state-of-the-art, secure, and visually stunning web application designed for municipal agencies and citizens to file, assign, audit, track, and resolve complaints and suggestions.

## 📖 Table of Contents
- [How It Works](#-how-it-works)
- [Tech Stack](#-tech-stack)
- [Core Architecture Pattern](#-core-architecture-pattern)
- [Design System Aesthetics](#-design-system-aesthetics)
- [Local Setup Guide](#-local-setup-guide)
- [Online Deployment Guide](#-online-deployment-guide)
- [GitHub Repository Setup](#-github-repository-setup)
- [Test Accounts](#-pre-seeded-test-accounts)

---

## 🚀 How It Works
The system acts as a centralized bridge between **Citizens** and **Administrators / Staff**. 
1. **Citizens** log in to submit complaints (attaching image or PDF evidence) and track the status of their tickets. They can leave comments and review the resolution logs.
2. **Administrators** have global oversight. They can create categories, manage user roles (e.g., promote a citizen to staff), assign tickets to specific officers, and deactivate accounts.
3. **Staff Officers** receive assigned tickets. They review the issues, update the ticket status (e.g., In Progress, Resolved), and write resolution remarks that the citizens can see.

All of this operates on a seamless, single-page application (SPA) like experience utilizing asynchronous requests and a responsive glassmorphism UI.

---

## 🛠️ Tech Stack
CFMS is built with a modern, decoupled architecture:

### Frontend
- **HTML5 & CSS3 (Vanilla)**: Utilizes a custom Glassmorphism design system.
- **Vanilla JavaScript**: Handles DOM manipulation, routing logic, and state management without heavy frameworks.
- **Fetch API**: For asynchronous communication with the backend.

### Backend
- **FastAPI**: A high-performance Python web framework for building APIs with auto-generated Swagger UI documentation.
- **SQLAlchemy (ORM)**: Handles database queries and schema mapping securely.
- **Pydantic**: Provides robust data validation and serialization.
- **Uvicorn**: An ASGI web server implementation for Python.

### Database
- **MySQL**: The primary relational database used for production and rich querying.
- **SQLite (Fallback)**: Automatically generated if MySQL is unavailable, ensuring the application runs out-of-the-box locally.

---

## 🏗️ Core Architecture Pattern

```text
                  [ Web Browser View (Frontend) ]
                 HTML5 / Glassmorphism CSS / Vanilla JS
                             │       ▲
          AJAX requests (fetch)      │ JSON responses + JWT headers
                             ▼       │
                 [ FastAPI API Engine (Backend) ]
         Routing & Validation (Pydantic) ── Middleware (CORS)
                             │
                             ▼
                  [ Services & Operations ]
                   Auth/Hashing, Uploads, Stats
                             │
                             ▼
                   [ SQLAlchemy ORM Models ]
                    Base DDL Mapping Layer
                             │
                             ▼
                    [ MySQL / SQLite Server ]
```

---

## 🎨 Design System Aesthetics
CFMS features a state-of-the-art **Dark Mode / Glassmorphism** design:
- **Palette**: Royal Blue primary (`#3b82f6`), Emerald Green secondary (`#10b981`), Deep Slate backgrounds (`#0b0f19`).
- **Typography**: Google Font **Outfit** imports for clean sans-serif layouts.
- **Glassmorphic Panels**: Backdrop filter blur, white translucent borders, and subtle radial background ambient glows.
- **Micro-animations**: Dynamic scale scales on card hovers, fade-in loading steps, and glowing keyframe signals on active timeline dots.

---

## ⚙️ Local Setup Guide

### 1. Database Setup (MySQL)
1. Launch **MySQL Workbench** and connect to your local MySQL instance.
2. Open and run **`database/complaint_db.sql`** to initialize the database tables.
3. Run **`database/seed_data.sql`** to seed categories, test users, and sample data.

### 2. Configure Environment Variables
Review the **`.env`** file at the project root. Ensure your MySQL credentials match:
```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/complaint_db
SECRET_KEY=9a7c3e5d8b6f2a1c4e8d0f3b7a5e9d2c1b0a7f4e8c3d6f1a9b2c5d8e0f3a7c6b
```
*(Note: If the backend fails to connect to MySQL, it will automatically fall back to a local SQLite database `complaint_db.db`)*

### 3. Install Backend Dependencies
```bash
# Create and activate python virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install required python libraries
pip install -r requirements.txt
```

### 4. Run the FastAPI Server
```bash
uvicorn backend.main:app --reload
```
The API will run on `http://127.0.0.1:8000`. API docs available at `http://127.0.0.1:8000/docs`.

### 5. Launch the Frontend
Simply open **`frontend/index.html`** in your browser or use a local development server (like VS Code Live Server).

---

## 🌍 Online Deployment Guide

To host this application online so anyone can use it, you need to deploy the Backend, Frontend, and Database separately.

### 1. Database Deployment (PlanetScale / Aiven / Railway)
- Provision a managed MySQL database on a platform like **Railway** or **Aiven**.
- Obtain the external database connection string.
- Run the SQL scripts in `database/` against your remote database to set up tables and seed data.

### 2. Backend Deployment (Render / Heroku / Railway)
1. Push the repository to GitHub.
2. Create a new Web Service on **Render** (or Railway).
3. Connect your GitHub repository.
4. Set the build command to: `pip install -r requirements.txt`
5. Set the start command to: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
6. Add the Environment Variables (`DATABASE_URL`, `SECRET_KEY`) to the hosting dashboard using your remote database URL.
7. Once deployed, note down the backend's live URL (e.g., `https://cfms-api.onrender.com`).

### 3. Frontend Deployment (Vercel / Netlify / GitHub Pages)
Before deploying the frontend, you must point it to your live backend.
1. Open `frontend/js/api.js`.
2. Change `const API_BASE_URL = 'http://127.0.0.1:8000';` to your deployed backend URL:
   ```javascript
   const API_BASE_URL = 'https://cfms-api.onrender.com'; // Example
   ```
3. Commit this change and push it to GitHub.
4. Deploy the `frontend/` directory to **Vercel** or **Netlify**.
   - If using Netlify/Vercel, specify `frontend` as the root directory.
   - Alternatively, you can use **GitHub Pages** by setting the source to your main branch's `frontend` folder.

---

## 🐙 GitHub Repository Setup

To prepare this project for GitHub and ensure best practices:

1. **Add a `.gitignore` file** to ensure you don't push sensitive data or virtual environments. A `.gitignore` has already been added to the project root with the necessary exceptions.
2. **Initialize Git and Push**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit of CFMS"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git push -u origin main
   ```

---

## 👥 Pre-seeded Test Accounts

All test accounts use the password: **`password`**

| Role | Name | Email | Permissions |
|---|---|---|---|
| **Administrator** | System Admin | `admin@example.com` | Global Ticket Assignment, Role Promoting, Account Deactivation, Manage Categories |
| **Staff Officer 1**| Officer Jane | `staff@example.com` | Inspect & update assigned tickets, write resolution remarks |
| **Staff Officer 2**| Officer John | `officer@example.com` | Inspect & update assigned tickets, write resolution remarks |
| **Citizen 1** | Alice Citizen | `citizen@example.com` | Submit new tickets, track status logs, comment |
| **Citizen 2** | Bob Citizen | `bob@example.com` | Submit new tickets, track status logs, comment |
