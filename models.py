from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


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


# Green Heroes Models for Tree Planting Feature
class User(db.Model):
    __tablename__ = 'users'  # Avoid reserved 'user' keyword
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships with proper cascade
    tree_plantings = db.relationship('TreePlanting', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def total_points(self):
        """Calculate total points from tree plantings"""
        return db.session.query(db.func.sum(TreePlanting.points_awarded)).filter(TreePlanting.user_id == self.id).scalar() or 0
    
    @property
    def trees_planted(self):
        """Calculate total trees planted"""
        return db.session.query(db.func.count(TreePlanting.id)).filter(TreePlanting.user_id == self.id).scalar() or 0


class TreePlanting(db.Model):
    __tablename__ = 'tree_plantings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    tree_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    photo_filename = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    points_awarded = db.Column(db.Integer, default=100)
    verified = db.Column(db.Boolean, default=True)  # Auto-verified for now
    planted_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<TreePlanting {self.tree_type} at {self.location}>'
