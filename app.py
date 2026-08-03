"""
app.py
------
This is the main Flask application file. It contains all the ROUTES
(the URLs a user can visit) for the Water Meter Installation Tracker.

"""

import os
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, InstallationRequest

# Load variables from a local .env file (if one exists). This is where
# your Supabase connection string and secret key live - see .env.example.
load_dotenv()

app = Flask(__name__)

# Needed so flash messages (the little success/error banners) work.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "MOWASCO1234")

# Database connection.
# - If a DATABASE_URL is set (e.g. your Supabase Postgres connection
#   string), we use that - this is what production/deployment uses.
# - Otherwise we fall back to a local SQLite file, which is handy for
#   quick local testing without needing Supabase running.
database_url = os.environ.get("DATABASE_URL", "sqlite:///database.db")

# Supabase (and some hosts) sometimes give a URL starting with
# "postgres://" but SQLAlchemy needs "postgresql://" - this line fixes
# that automatically so you don't have to remember to edit it.
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Connect our db object (from models.py) to this app.
db.init_app(app)

# The statuses a request can move through, in order.
STATUS_CHOICES = ["Requested", "Assigned", "Scheduled", "Installed", "Cancelled"]


def parse_date(date_string):
    """Small helper: turns an HTML date input string ('2026-08-03')
    into a Python date object. Returns None if the field was empty."""
    if not date_string:
        return None
    return datetime.strptime(date_string, "%Y-%m-%d").date()


# ---------------------------------------------------------------------
# HOME PAGE
# ---------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------------------------------------
# NEW INSTALLATION REQUEST
# ---------------------------------------------------------------------
@app.route("/request", methods=["GET", "POST"])
def new_request():
    if request.method == "POST":
        new_entry = InstallationRequest(
            customer_name=request.form["customer_name"],
            national_id=request.form["national_id"],
            phone=request.form["phone"],
            email=request.form.get("email") or None,
            address=request.form["address"],
            area=request.form["area"],
            gps_location=request.form.get("gps_location") or None,
            meter_type=request.form["meter_type"],
            connection_type=request.form["connection_type"],
            preferred_date=parse_date(request.form.get("preferred_date")),
            notes=request.form.get("notes"),
            status="Requested",
        )
        db.session.add(new_entry)
        db.session.commit()

        flash("Installation request submitted successfully.", "success")
        return redirect(url_for("new_request"))

    return render_template("request.html")


# ---------------------------------------------------------------------
# DASHBOARD (list + search + summary cards)
# ---------------------------------------------------------------------
@app.route("/dashboard")
def dashboard():
    query = InstallationRequest.query

    # --- Search handling ---
    search_term = request.args.get("q", "").strip()
    search_field = request.args.get("field", "customer_name")

    if search_term:
        column_map = {
            "customer_name": InstallationRequest.customer_name,
            "phone": InstallationRequest.phone,
            "area": InstallationRequest.area,
            "status": InstallationRequest.status,
        }
        column = column_map.get(search_field, InstallationRequest.customer_name)
        query = query.filter(column.ilike(f"%{search_term}%"))

    requests_list = query.order_by(InstallationRequest.created_at.desc()).all()

    # --- Summary cards ---
    all_requests = InstallationRequest.query.all()
    summary = {
        "total": len(all_requests),
        "pending": len([r for r in all_requests if r.status in ("Requested", "Assigned")]),
        "scheduled": len([r for r in all_requests if r.status == "Scheduled"]),
        "completed": len([r for r in all_requests if r.status == "Installed"]),
        "cancelled": len([r for r in all_requests if r.status == "Cancelled"]),
    }

    return render_template(
        "dashboard.html",
        requests=requests_list,
        summary=summary,
        search_term=search_term,
        search_field=search_field,
    )


# ---------------------------------------------------------------------
# EDIT REQUEST (Supervisor updates technician / status / date / notes)
# ---------------------------------------------------------------------
@app.route("/edit/<int:request_id>")
def edit_request(request_id):
    entry = InstallationRequest.query.get_or_404(request_id)
    return render_template("edit.html", entry=entry, status_choices=STATUS_CHOICES)


@app.route("/update/<int:request_id>", methods=["POST"])
def update_request(request_id):
    entry = InstallationRequest.query.get_or_404(request_id)

    entry.technician = request.form.get("technician") or None
    entry.status = request.form.get("status", entry.status)
    entry.installation_date = parse_date(request.form.get("installation_date"))
    entry.notes = request.form.get("notes")

    db.session.commit()
    flash("Installation request updated.", "success")
    return redirect(url_for("dashboard"))


# ---------------------------------------------------------------------
# DELETE REQUEST
# ---------------------------------------------------------------------
@app.route("/delete/<int:request_id>", methods=["POST"])
def delete_request(request_id):
    entry = InstallationRequest.query.get_or_404(request_id)
    db.session.delete(entry)
    db.session.commit()
    flash("Installation request deleted.", "info")
    return redirect(url_for("dashboard"))


# ---------------------------------------------------------------------
# Create the database tables the first time the app runs.
# ---------------------------------------------------------------------
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
