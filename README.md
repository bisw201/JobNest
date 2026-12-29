# JobNest 🚀

### Full-Stack Job Portal | FastAPI · React · PostgreSQL

JobNest is a full-stack job portal application designed to connect job seekers with employers through a centralized platform. It provides job discovery, application management, employer job postings, and administrative controls.

The project is built with **FastAPI, PostgreSQL, React, and JWT-based authentication**, following a modular backend architecture and role-based access control.

---

## ✨ Features

### 👤 Authentication & Authorization
- User registration and login.
- JWT-based authentication.
- Password hashing using Argon2.
- Role-based access control.
- Protected frontend routes and backend endpoints.
- Support for Candidate, Employer, and Admin roles.

### 🎓 Candidate Module
- Candidate dashboard.
- Candidate profile management.
- Browse and search job opportunities.
- Filter jobs by relevant criteria.
- Sorting and pagination.
- View detailed job information.
- Apply for jobs.
- Track submitted applications.
- Save and manage favourite jobs.
- Receive application notifications.

### 🏢 Employer Module
- Employer dashboard.
- Create and manage employer profiles.
- Create, update, and delete job postings.
- Manage job listings.
- View applications received.
- Review candidate applications.
- Update application statuses.
- Automatic notifications for application updates.

### 🛡️ Admin Module
- Admin dashboard with platform statistics.
- View and manage registered users.
- Activate and deactivate user accounts.
- View individual user details.
- Moderate job postings.
- Publish draft jobs.
- Close published jobs.
- Reopen closed jobs.
- Delete job postings.

---

## 🧰 Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- Alembic
- Pydantic
- PyJWT
- Argon2
- pytest

### Frontend
- React
- Vite
- JavaScript
- Tailwind CSS
- Axios
- React Router
- Lucide React

### Development Tools
- Git and GitHub
- VS Code
- Swagger UI
- PostgreSQL

---

## 🏗️ Project Architecture

```text
JobNest/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── dependencies/
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── tests/
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   │
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

## ⚙️ Getting Started

Follow these instructions to run JobNest locally.

### Prerequisites

Make sure you have installed:

- Python 3.12 or compatible project-supported version.
- Node.js and npm.
- PostgreSQL.
- Git.

### 1. Clone the Repository

```bash
git clone git@github.com:bisw201/JobNest.git
cd JobNest
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your backend environment variables in the `.env` file according to the application's settings.

Create the PostgreSQL database and configure its connection details.

Run database migrations:

```bash
alembic upgrade head
```

Start the FastAPI development server:

```bash
python -m uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Configure the API base URL if required by your frontend configuration.

Start the development server:

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 🧪 Testing

JobNest includes automated backend tests using pytest.

Navigate to the backend directory:

```bash
cd backend
```

Run the test suite:

```bash
python -m pytest -v
```

**Current test result:** 253 tests passed.

Build the frontend for production:

```bash
cd frontend
npm run build
```

---

## 🔐 Security

JobNest incorporates several security mechanisms:

- JWT-based authentication.
- Argon2 password hashing.
- Role-based authorization.
- Protected API endpoints.
- Protected frontend routes.
- Backend-side authorization checks.
- Employer and resource ownership checks.

---

## 🎯 Project Goals

JobNest was developed to demonstrate practical full-stack application development, including:

- REST API design with FastAPI.
- Relational database modelling with PostgreSQL.
- ORM-based database operations using SQLAlchemy.
- Database migrations with Alembic.
- Authentication and authorization.
- React frontend development.
- API integration using Axios.
- Automated backend testing using pytest.
- Modular and maintainable application architecture.

---

## 🚧 Future Improvements

- Docker and Docker Compose integration.
- Production deployment.
- CI/CD pipeline.
- Enhanced search capabilities.
- Production monitoring and logging.

---

## 👨‍💻 Author

**Biswajit Khatick**

GitHub: [@bisw201](https://github.com/bisw201)

Project Repository: [JobNest](https://github.com/bisw201/JobNest)

---

## 📄 License

This project is currently intended for learning and portfolio demonstration purposes.

A formal open-source license can be added separately.
