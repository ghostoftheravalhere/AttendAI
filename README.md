# Smart Attendance System

A production-minded Django attendance management system for colleges and companies.

## Features

- Role-aware authentication for administrators, teachers, and students
- Student, teacher, department, semester, division, and subject management
- Attendance sessions with bulk marking, editing, deletion, history, and percentages
- Dashboard cards, recent attendance, Chart.js summaries, and quick actions
- CSV and PDF reports for daily, weekly, monthly, department, student, and teacher views
- Bootstrap 5 responsive UI with sidebar navigation
- Admin search, filters, and image previews
- Service layer prepared for future OpenCV/face-recognition integration
- Sample data command and automated tests

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_sample_data
.\.venv\Scripts\python.exe manage.py runserver
```

Sample credentials after seeding:

- Admin: `admin` / `Admin@12345`
- Teacher: `teacher` / `Teacher@12345`
- Student: `student` / `Student@12345`

## Project Structure

- `accounts`: profile roles and auth helpers
- `students`: student and academic master data
- `teachers`: teacher profiles
- `attendance`: sessions, records, percentages, and AI-ready services
- `dashboard`: home dashboard and statistics
- `reports`: filtered reporting plus CSV/PDF export
- `templates`: reusable Bootstrap templates
- `static`: project CSS and JavaScript
