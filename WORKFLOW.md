# Student Exam Preparation System - Complete Workflow

---

## 1. System Overview

A platform for **final-year students** to practice past **GC (General Certificate) national exams**. Exams are organized by **exam year** (e.g., 2021, 2022, 2023) and **subject** (Math, English, Physics, etc.).

**Core Flow:** Login -> See past GC exam years -> Select year -> See subjects -> Start exam

---

## 2. System Architecture

```
STUDENTEXAMPREPARATION/
  config/            # Django project settings, URLs, WSGI
  core/              # Single Django app with ALL models/views/serializers
    models.py        # City, School, User, Subject, Question, Exam, Result, Badge, University, Scholarship, Application, Notification
    views.py         # All API views and ViewSets
    serializers.py   # All DRF serializers
    urls.py          # All URL routing
    admin.py         # Django admin configuration
    management/
      commands/
        seed_comprehensive.py  # Database seeder
  flutter_app/       # Flutter mobile/web app
    lib/
      models/        # Data models (User, School, Exam, ExamYear, etc.)
      services/      # API service with JWT auth
      providers/     # Auth provider (state management)
      config/        # App configuration (base URL)
      screens/
        auth/        # Login, Register, Pending Approval, School Manager Dashboard
        dashboard/   # Student dashboard
        exam/        # Exam Year list, Subject list, Exam taking
        results/     # Results & Analytics
        ranking/     # National/School/City rankings
        university/  # University & Scholarship portal
        notifications/ # Notifications
  Dockerfile         # Production container
  docker-compose.yml # PostgreSQL + Redis + Django + Nginx
  nginx.conf         # Reverse proxy config
  requirements.txt   # Python dependencies
```

---

## 3. User Roles & Permissions

| Role | Description | Permissions |
|------|-------------|-------------|
| **Student** | Final-year student preparing for GC exams | Register, take exams (after approval), view dashboard/rankings/results |
| **School Manager** | Class representative / school admin | Approve/reject students from their school + all student features |
| **Super Admin** | System administrator | Create cities/schools, assign managers, CRUD on all resources, full control |

---

## 4. Approval Flow (Step by Step)

```
Student Registers
       |
       v
  status = "pending"
  (Cannot access dashboard or exams)
       |
       v
School Manager Logs In
       |
       v
Sees pending students list
(only from their own school)
       |
       v
Manager clicks APPROVE or REJECT
       |
    +--+--+
    |     |
    v     v
 APPROVED  REJECTED
    |        |
    v        v
 Student    Student sees
 can log in  rejection msg
 & access    & contacts
 system      school
```

**API calls in this flow:**
1. `POST /api/auth/register/` with school selection -> status=pending
2. `GET /api/auth/approval-status/` -> check if approved
3. `GET /api/approval/pending-students/` -> school manager sees pending list
4. `POST /api/approval/approve-student/<id>/ {"action": "approve"}` or `{"action": "reject"}`
5. After approval, student gets full system access

**Frontend behavior:**
- Pending student sees "Pending Approval" screen with check status button
- Approved student is redirected to dashboard
- Rejected student sees rejection message
- School Manager sees a dedicated dashboard with approve/reject buttons

---

## 5. School & City Management

**Structure:**
```
City (1) ----< School (N) ----< Students (N)
                    |
                    +-- Manager (1)
```

**Rules:**
- Only Super Admin can create cities and schools
- Only Super Admin can assign a school manager to a school
- Students MUST select school from a dropdown (no manual input)
- City is automatically derived from the selected school
- No separate city selection by student

**API endpoints:**
- `GET /api/cities/` - List all cities
- `GET /api/schools/` - List all schools (filterable by city)
- `POST /api/cities/` - Create city (admin only)
- `POST /api/schools/` - Create school (admin only)

---

## 6. Exam Browsing Flow

Exams are organized by two dimensions: **exam_year** (when the GC exam was given) and **subject**.

| Field | What It Means | Example Values |
|-------|---------------|----------------|
| **exam_year** | The year the GC exam was given | 2021, 2022, 2023, 2024, 2025 |
| **subject** | The academic subject | Mathematics, English, Physics, Chemistry, Biology, History, Geography, Economics, Entrepreneurship |

**Browsing flow in the app:**
1. Student sees **list of past GC exam years** (2021-2025)
2. Selects an **exam year** to see all subjects for that year
3. Selects a **subject** to see available exams
4. Clicks an exam to start taking it

**API Endpoints:**
- `GET /api/exam-years/` - List all GC exam years with subject/exam counts
- `GET /api/exam-years/<year>/subjects/` - Subjects + exams for a specific year

**Example response from `/api/exam-years/`:**
```json
[
  {"exam_year": 2025, "exam_count": 9, "subject_count": 9, "subjects": ["Biology", "Chemistry", ...]},
  {"exam_year": 2024, "exam_count": 9, "subject_count": 9, "subjects": [...]}
]
```

---

## 7. Complete API Reference

### Authentication
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register/` | No | Register student (requires school_id) |
| POST | `/api/auth/login/` | No | JWT login (returns access + refresh tokens) |
| POST | `/api/auth/token/refresh/` | No | Refresh access token |
| GET | `/api/auth/profile/` | Yes | Get current user profile |
| PUT | `/api/auth/profile/update/` | Yes | Update profile |
| POST | `/api/auth/change-password/` | Yes | Change password |
| GET | `/api/auth/approval-status/` | Yes | Check approval status |

### Approval System
| Method | Endpoint | Role | Description |
|--------|----------|------|-------------|
| GET | `/api/approval/pending-students/` | School Manager | View pending students for your school |
| POST | `/api/approval/approve-student/<id>/` | School Manager | Approve or reject a student |

### Cities & Schools
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/cities/` | Yes | List cities |
| POST | `/api/cities/` | Admin | Create city |
| GET | `/api/schools/` | Yes | List schools (filter: ?city=1) |
| POST | `/api/schools/` | Admin | Create school + assign manager |

### Exam Year Browsing
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/exam-years/` | No | List all GC exam years with subject counts |
| GET | `/api/exam-years/<year>/subjects/` | No | Subjects + exams for a specific year |

### Subjects & Questions
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/subjects/` | Yes | List subjects |
| GET | `/api/questions/` | Yes | List questions (students see without answers) |
| GET | `/api/questions/<id>/` | Yes | Question detail (students: no correct_answer) |

### Exams
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/exams/` | Yes | List exams (filter: ?exam_year=2023&subject=1) |
| GET | `/api/exams/<id>/` | Yes | Exam detail with questions |
| GET | `/api/exams/<id>/start/` | Approved | Get exam questions (randomized for mocks) |
| POST | `/api/exams/<id>/submit/` | Approved | Submit answers, auto-score |

### Results & Analytics
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/results/` | Yes | List student's results |
| GET | `/api/results/<id>/` | Yes | Result detail with answers |
| GET | `/api/results/analytics/` | Yes | Performance analytics (subject perf, weak areas, trend) |

### Rankings
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/rankings/national/` | Yes | National ranking (paginated, approved only) |
| GET | `/api/rankings/school/` | Yes | School ranking (?school=1 or auto from user) |
| GET | `/api/rankings/city/` | Yes | City ranking (?city=1 or auto from user) |
| GET | `/api/rankings/leaderboard/` | Yes | Top 10 nationally |

### Universities & Scholarships
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/universities/` | Yes | List universities |
| GET | `/api/scholarships/` | Yes | List scholarships |
| POST | `/api/applications/` | Yes | Apply to university/scholarship |

### Notifications
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/notifications/` | Yes | List user notifications |
| POST | `/api/notifications/<id>/mark-read/` | Yes | Mark as read |
| POST | `/api/notifications/mark-all-read/` | Yes | Mark all as read |

### Other
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/dashboard/` | Approved | Student dashboard summary |
| GET | `/api/ai/recommendations/` | Yes | Rule-based study recommendations |
| GET | `/api/badges/` | Yes | User's earned badges |

### API Documentation
| URL | Description |
|-----|-------------|
| `http://localhost:8080/api/docs/` | Swagger UI |
| `http://localhost:8080/api/redoc/` | ReDoc |
| `http://localhost:8080/api/schema/` | OpenAPI schema |

---

## 8. Database Models

```
City
  id, name

School
  id, name, city (FK -> City), manager (FK -> User), is_active

User (Custom AbstractUser)
  id, username, email, first_name, last_name
  role: student | school_manager | admin
  approval_status: pending | approved | rejected
  school (FK -> School)
  avatar_url, bio
  total_score, exams_taken (denormalized for rankings)

Subject
  id, name (unique), description
  Examples: Mathematics, English, Physics, Chemistry, Biology,
            History, Geography, Economics, Entrepreneurship

Question
  id, subject (FK), question_text, option_a/b/c/d
  correct_answer (A/B/C/D), explanation, difficulty (easy/medium/hard)
  created_by (FK -> User)

Exam
  id, title, description, exam_year (e.g. 2023)
  subject (FK), duration_minutes, is_mock, is_active
  questions (M2M through ExamQuestion)
  created_by (FK -> User)

ExamQuestion
  exam (FK), question (FK), order

Result
  id, student (FK), exam (FK), score, total_questions
  correct_answers, time_taken_seconds, answers (JSON)
  unique_together: [student, exam]

Badge
  id, student (FK), tier (gold/silver/bronze), reason

University
  id, name, location, description, requirements, website, logo_url, is_active

Scholarship
  id, title, university (FK), description, eligibility_criteria
  amount, deadline, application_url, is_active

Application
  id, student (FK), university (FK), scholarship (FK)
  status (pending/accepted/rejected), message

Notification
  id, user (FK), title, message, notification_type, is_read
```

---

## 9. Frontend (Flutter) Screens

| Screen | Route | Description |
|--------|-------|-------------|
| Splash | `/` | Checks auth state + approval status |
| Login | `/login` | JWT login form |
| Register | `/register` | Registration with school dropdown, city auto-fill |
| Pending Approval | `/pending-approval` | Shows pending/rejected status, check status button |
| Dashboard | `/dashboard` | Student stats, subject performance, recent results, quick actions |
| School Manager Dashboard | (embedded) | Pending student list with approve/reject buttons |
| Exam Years | `/exams` | List of past GC exam years (2021-2025) |
| Subject List | (navigated) | Subjects for a selected exam year |
| Exam List | (navigated) | Exams for a specific year + subject |
| Exam Taking | (navigated) | Timer, question navigation, answer tracking |
| Results | `/results` | Student's exam results |
| Analytics | (embedded) | Subject performance, weak subjects, score trend |
| Rankings | `/ranking` | National, School, City tabs + leaderboard |
| Universities | `/universities` | University & scholarship portal with apply |
| Notifications | `/notifications` | Notification list with mark-read |

**Bottom Navigation:** Dashboard | Exams | Results | Rankings

---

## 10. Quick Start (Development)

### Backend (Django)
```bash
cd STUDENTEXAMPREPARATION

# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate           # Windows
# source .venv/bin/activate      # Linux/Mac

# 2. Install dependencies
pip install django djangorestframework djangorestframework-simplejwt \
    django-filter drf-spectacular django-cors-headers

# 3. Run migrations
python manage.py migrate

# 4. Seed the database
python manage.py seed_comprehensive

# 5. Start the server
python manage.py runserver 8080
```

### Flutter App
```bash
cd flutter_app

# 1. Install dependencies
flutter pub get

# 2. Run on Chrome (web)
flutter run -d chrome

# 3. Run on Android emulator
flutter run -d emulator-5554

# 4. Build web release
flutter build web --release
```

### Docker (Production)
```bash
docker-compose up --build
```

---

## 11. Test Accounts

| Username | Password | Role | School | Approval |
|----------|----------|------|--------|----------|
| admin | Admin@1234 | Super Admin | -- | Approved |
| manager1 | Manager@1234 | School Manager | Green Hills Academy | Approved |
| manager2 | Manager@1234 | School Manager | King David Academy | Approved |
| student1 | Student@1234 | Student | (varies) | **PENDING** |
| student4 | Student@1234 | Student | (varies) | Approved |

> Students 4-30 are approved. Students 1-3 are pending for demo purposes.
> All managers use password: `Manager@1234`
> All students use password: `Student@1234`

### Schools & Managers

| School | City | Manager Username |
|--------|------|-----------------|
| Green Hills Academy | Kigali | manager1 |
| King David Academy | Kigali | manager2 |
| Lycee de Kigali | Kigali | manager3 |
| APAPEC | Butare | manager4 |
| Groupe Scolaire Officiel | Butare | manager5 |
| Ecole Technique | Gisenyi | manager6 |
| College Saint Andre | Ruhengeri | manager7 |
| Kigali International School | Kigali | manager8 |
| Inyemera Academy | Kibuye | manager9 |
| Nyamingenzi School | Cyangugu | manager10 |
| Byumba High School | Byumba | manager11 |
| Gitarama Secondary | Gitarama | manager12 |

---

## 12. Seeded Data Summary

| Entity | Count |
|--------|-------|
| Cities | 8 |
| Schools | 12 |
| School Managers | 12 |
| Students (approved) | 27 |
| Students (pending) | 3 |
| Subjects | 9 |
| Questions | 90 |
| Exams | 45 (9 subjects x 5 GC years) |
| Results | 140 |
| Badges | 17 |
| Universities | 6 |
| Scholarships | 5 |
| Applications | 15 |
| Notifications | 57 |

---

## 13. Deployment

### Production Stack
- **Django** + **Gunicorn** (4 workers)
- **PostgreSQL** (production database)
- **Redis** (cache backend)
- **Nginx** (reverse proxy, static files)

### Environment Variables (for production)
```
DEBUG=False
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@db:5432/examprep
REDIS_URL=redis://redis:6379/0
ALLOWED_HOSTS=your-domain.com
```

### Docker Commands
```bash
# Build and start all services
docker-compose up --build

# Stop all services
docker-compose down

# View logs
docker-compose logs -f django
```

---

## 14. Key Security Features

- **JWT Authentication** with access + refresh tokens
- **Role-Based Access Control** (student, school_manager, admin)
- **Approval System** - students cannot access system until approved
- **CORS** configured for frontend communication
- **Password validation** via Django's built-in validators
- **Prevent double submission** of exams
- **School-scoped data** - managers only see their school's pending students
- **Rankings** only include approved students
