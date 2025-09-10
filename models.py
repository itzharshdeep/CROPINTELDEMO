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


# Marketplace Models
class CropPrice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100), nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    market_location = db.Column(db.String(100), nullable=False)
    date_updated = db.Column(db.DateTime, default=datetime.utcnow)
    quality_grade = db.Column(db.String(20), default='A')  # A, B, C grades


class Equipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100),
                         nullable=False)  # Tractor, Harvester, etc.
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    condition = db.Column(db.String(50),
                          nullable=False)  # New, Used, Refurbished
    seller_name = db.Column(db.String(100), nullable=False)
    seller_contact = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    is_available = db.Column(db.Boolean, default=True)


class CropListing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100), nullable=False)
    quantity_kg = db.Column(db.Float, nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    quality_grade = db.Column(db.String(20), default='A')
    harvest_date = db.Column(db.Date, nullable=False)
    seller_name = db.Column(db.String(100), nullable=False)
    seller_contact = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    is_available = db.Column(db.Boolean, default=True)
