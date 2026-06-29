# AttendAI - Smart AI Attendance System

AttendAI is a Django 5 attendance management system with student/teacher records, reports, and an AI face-recognition attendance workflow for internship demonstrations.

## Features

- Role-aware authentication for administrators, teachers, and students
- Student, teacher, department, semester, division, and subject management
- Attendance sessions with bulk marking, editing, deletion, history, and percentages
- Dashboard cards, recent attendance, Chart.js summaries, and quick actions
- CSV and PDF reports for daily, weekly, monthly, department, student, and teacher views
- Bootstrap 5 responsive UI with sidebar navigation
- Admin search, filters, and image previews
- AI face registration with multiple images per student
- OpenCV/DeepFace-powered face embeddings with OpenCV fallback
- Live browser camera recognition that marks attendance automatically
- AI recognition history with confidence values and frame previews
- Sample data command and automated tests

## Dependencies

- Python 3.12+
- Django 5
- SQLite
- Bootstrap 5 and Chart.js
- Pillow
- OpenCV
- NumPy
- DeepFace / TensorFlow
- ReportLab

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_sample_data
```

## Running the Project

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

Sample credentials after seeding:

- Admin: `admin` / `Admin@12345`
- Teacher: `teacher` / `Teacher@12345`
- Student: `student` / `Student@12345`

## AI Attendance Workflow

1. Log in as the sample teacher or admin.
2. Go to **Attendance** and create today's attendance session for a class.
3. Go to **AI Attendance > Register Face**.
4. Select a student and upload multiple clear face images. Images are stored under `media/students/`, and embeddings are generated automatically.
5. Go to **AI Attendance > Start Recognition**.
6. Select today's session and start the camera.
7. Registered students are recognized with a confidence score and marked present automatically.
8. Unknown faces are ignored, and duplicate attendance is prevented within the same session.
9. Check **AI Attendance > Recognition History** and **Reports** for results.

## Reports

- Daily report
- Weekly report
- Monthly report
- Student-wise report
- CSV export
- PDF export

## Verification

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py test
```

## Project Structure

- `accounts`: profile roles and auth helpers
- `students`: student and academic master data
- `teachers`: teacher profiles
- `attendance`: sessions, records, percentages, and AI-ready services
- `dashboard`: home dashboard and statistics
- `reports`: filtered reporting plus CSV/PDF export
- `templates`: reusable Bootstrap templates
- `static`: project CSS and JavaScript
