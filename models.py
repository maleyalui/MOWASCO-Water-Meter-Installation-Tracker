"""
models.py
----------
This file defines what our database table looks like.
We are using SQLAlchemy, which lets us write Python classes
instead of raw SQL to describe our tables.

There is only ONE table in this project: InstallationRequest.
Every water meter installation request a customer makes becomes
one row in this table.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# db is created here (not in app.py) so both app.py and models.py
# can import the same db object without circular import problems.
db = SQLAlchemy()


class InstallationRequest(db.Model):
    __tablename__ = "installation_request"

    id = db.Column(db.Integer, primary_key=True)

    # Customer details
    customer_name = db.Column(db.String(150), nullable=False)
    national_id = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), nullable=True)  # optional
    address = db.Column(db.String(250), nullable=False)
    area = db.Column(db.String(150), nullable=False)
    gps_location = db.Column(db.String(150), nullable=True)  # optional

    # Installation details
    meter_type = db.Column(db.String(100), nullable=False)
    connection_type = db.Column(db.String(100), nullable=False)
    preferred_date = db.Column(db.Date, nullable=True)

    # Fields the Supervisor fills in later
    technician = db.Column(db.String(150), nullable=True)
    installation_date = db.Column(db.Date, nullable=True)

    # Status moves: Requested -> Assigned -> Scheduled -> Installed
    # or Requested -> Cancelled
    status = db.Column(db.String(50), nullable=False, default="Requested")

    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<InstallationRequest {self.id} - {self.customer_name}>"
