# MOWASCO Water Meter Installation Tracker

A simple Flask + SQLite web app for tracking water meter installation
requests from submission to completion.

## Features
- Register new installation requests
- Dashboard with summary cards (Total / Pending / Scheduled / Completed / Cancelled)
- Search by customer name, phone, area, or status
- Assign technician & update status (Requested → Assigned → Scheduled → Installed, or → Cancelled)
- Edit and delete requests

## Setup

1. Create a virtual environment (recommended):
   ```
   python3 -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Run the app:
   ```
   python app.py
   ```

4. Open your browser at: http://127.0.0.1:5000

The SQLite database file (`database.db`) is created automatically the
first time you run the app — no manual database setup needed.

## Project Structure
```
mowasco-meter-tracker/
├── app.py              # Routes / app logic
├── models.py            # Database model (InstallationRequest)
├── requirements.txt
├── templates/            # HTML pages (Jinja2 + Bootstrap 5)
├── static/
│   ├── css/style.css
│   └── js/script.js
└── README.md
```

## Notes for extending this later
- Currently there's no login system — anyone can act as Customer
  Service Officer, Supervisor, or Technician. If you want role-based
  access, that's the natural next step (Flask-Login is a good fit).
- `app.config["SECRET_KEY"]` is set to a placeholder — change it
  before deploying anywhere public.
- GPS location is stored as free text; if you want it clickable on a
  map later, that's an easy add with Leaflet.js.
