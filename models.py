from app import db
from datetime import datetime

class CropInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    planting_season = db.Column(db.String(50))
    harvest_time = db.Column(db.String(50))
    care_instructions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class UserQuery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    location = db.Column(db.String(100))
    crop_type = db.Column(db.String(100))
    season = db.Column(db.String(50))
    query_type = db.Column(db.String(50))  # prediction, disease, pest
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
