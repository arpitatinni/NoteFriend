# NoteFriend

A university past paper and notes repository web app built with Flask.

## Features
- Upload and download past exam papers and notes (PDF)
- Search by course name, course code, department, year or tags
- User registration and login
- Admin dashboard to approve, reject or unpublish uploads
- Star rating system on papers

## Tech Stack
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt
- **Database:** SQLite
- **Frontend:** Bootstrap 5, Bootstrap Icons
- **File handling:** Werkzeug

## Setup Instructions

1. Clone the repository
```bash
   git clone https://github.com/YOUR_USERNAME/NoteFriend.git
   cd NoteFriend
```

2. Create and activate virtual environment
```bash
   python -m venv venv
   venv\Scripts\activate
```

3. Install dependencies
```bash
   pip install -r requirements.txt
```

4. Seed the database
```bash
   python seed.py
```

5. Run the app
```bash
   python run.py
```

6. Open `http://127.0.0.1:5000` in your browser

## Default Admin Account
- Email: `admin@examarchive.com`
- Password: `admin123`
