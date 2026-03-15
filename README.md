# CounselPro - Student Counseling System

## Quick Start (1 Click)

**Double-click: `OPEN_ME.bat`**

This will:
1. Start Django backend
2. Open the application in your browser
3. Everything works automatically!

## Files Structure

### Essential Files:
- **`standalone.html`** - Main application (open this in browser)
- **`OPEN_ME.bat`** - Auto-start script (easiest way)
- **`SIMPLE_INSTRUCTIONS.txt`** - Quick guide
- **`manage.py`** - Django management
- **`requirements.txt`** - Python dependencies
- **`create_initial_data.py`** - Setup branches data
- **`db.sqlite3`** - Database

### Backend Folders:
- **`backend/`** - Django settings
- **`api/`** - REST API code

## Features

✅ Student Registration with OTP
✅ Admin Registration
✅ Login System
✅ Floating Particles Background
✅ Merit List & Seat Allocation
✅ Payment System
✅ Offer Letter Generation
✅ Backend Status Indicator

## How It Works

1. Backend runs on `http://127.0.0.1:8000`
2. Frontend (`standalone.html`) connects automatically
3. Green dot = Backend Online
4. Red dot = Backend Offline

## Manual Start

If you prefer manual control:

1. Start backend: `python manage.py runserver`
2. Open `standalone.html` in browser

## Requirements

- Python 3.7+
- Django 5.2.7
- All packages in requirements.txt

## First Time Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python create_initial_data.py
```

Then run `OPEN_ME.bat`

## Support

Check `SIMPLE_INSTRUCTIONS.txt` for detailed guide.