from app import db
from datetime import datetime
import secrets


class ChildProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    share_token = db.Column(db.String(32), unique=True, nullable=False, default=lambda: secrets.token_urlsafe(16))

    # Basic info
    name = db.Column(db.String(150), nullable=False)
    age = db.Column(db.String(10))
    blood_type = db.Column(db.String(10))
    photo_url = db.Column(db.String(300))

    # Medical
    allergies = db.Column(db.Text)          # comma-separated
    medications = db.Column(db.Text)
    conditions = db.Column(db.Text)
    food_restrictions = db.Column(db.Text)

    # Doctor
    doctor_name = db.Column(db.String(150))
    doctor_phone = db.Column(db.String(50))
    hospital = db.Column(db.String(150))

    # Emergency contacts
    contact1_name = db.Column(db.String(150))
    contact1_phone = db.Column(db.String(50))
    contact1_relation = db.Column(db.String(50))
    contact2_name = db.Column(db.String(150))
    contact2_phone = db.Column(db.String(50))
    contact2_relation = db.Column(db.String(50))

    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def list_field(self, field):
        val = getattr(self, field)
        if not val:
            return []
        return [x.strip() for x in val.split(',') if x.strip()]
