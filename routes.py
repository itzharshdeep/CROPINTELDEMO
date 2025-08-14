from flask import render_template, request, jsonify, flash, redirect, url_for
from app import app
from data import CROP_DATA, DISEASE_DATA, PEST_DATA, get_weather_data, predict_crop_yield
import logging

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/crops')
def crops():
    crop_name = request.args.get('search', '').lower()
    filtered_crops = CROP_DATA
    
    if crop_name:
        filtered_crops = {k: v for k, v in CROP_DATA.items() 
                         if crop_name in k.lower() or crop_name in v.get('description', '').lower()}
    
    return render_template('crops.html', crops=filtered_crops, search_term=crop_name)

@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    result = None
    if request.method == 'POST':
        location = request.form.get('location')
        crop_type = request.form.get('crop_type')
        season = request.form.get('season')
        area = request.form.get('area', type=float)
        
        if location and crop_type and season and area:
            result = predict_crop_yield(crop_type, location, season, area)
        else:
            flash('Please fill in all fields', 'error')
    
    return render_template('prediction.html', crops=list(CROP_DATA.keys()), result=result)

@app.route('/weather')
def weather():
    location = request.args.get('location', 'London')  # Default location
    weather_data = get_weather_data(location)
    return render_template('weather.html', weather=weather_data, location=location)

@app.route('/diseases')
def diseases():
    crop_filter = request.args.get('crop', '').lower()
    filtered_diseases = DISEASE_DATA
    
    if crop_filter:
        filtered_diseases = {k: v for k, v in DISEASE_DATA.items() 
                           if crop_filter in v.get('affected_crops', [])}
    
    return render_template('diseases.html', diseases=filtered_diseases, 
                         crops=list(CROP_DATA.keys()), selected_crop=crop_filter)

@app.route('/pests')
def pests():
    crop_filter = request.args.get('crop', '').lower()
    filtered_pests = PEST_DATA
    
    if crop_filter:
        filtered_pests = {k: v for k, v in PEST_DATA.items() 
                         if crop_filter in v.get('affected_crops', [])}
    
    return render_template('pests.html', pests=filtered_pests, 
                         crops=list(CROP_DATA.keys()), selected_crop=crop_filter)

@app.route('/calendar')
def calendar():
    return render_template('calendar.html', crops=CROP_DATA)

# Marketplace Routes
@app.route('/marketplace')
def marketplace():
    from models import CropPrice, Equipment, CropListing
    
    # Get latest crop prices
    crop_prices = CropPrice.query.order_by(CropPrice.date_updated.desc()).limit(10).all()
    
    # Get available equipment
    equipment = Equipment.query.filter_by(is_available=True).order_by(Equipment.date_posted.desc()).limit(6).all()
    
    # Get crop listings
    crop_listings = CropListing.query.filter_by(is_available=True).order_by(CropListing.date_posted.desc()).limit(6).all()
    
    return render_template('marketplace.html', 
                         crop_prices=crop_prices,
                         equipment=equipment, 
                         crop_listings=crop_listings)

@app.route('/marketplace/prices')
def crop_prices():
    from models import CropPrice
    
    crop_filter = request.args.get('crop', '')
    location_filter = request.args.get('location', '')
    
    query = CropPrice.query
    
    if crop_filter:
        query = query.filter(CropPrice.crop_name.ilike(f'%{crop_filter}%'))
    if location_filter:
        query = query.filter(CropPrice.market_location.ilike(f'%{location_filter}%'))
    
    prices = query.order_by(CropPrice.date_updated.desc()).all()
    return render_template('crop_prices.html', prices=prices, crop_filter=crop_filter, location_filter=location_filter)

@app.route('/marketplace/equipment')
def equipment_list():
    from models import Equipment
    
    category_filter = request.args.get('category', '')
    condition_filter = request.args.get('condition', '')
    
    query = Equipment.query.filter_by(is_available=True)
    
    if category_filter:
        query = query.filter(Equipment.category.ilike(f'%{category_filter}%'))
    if condition_filter:
        query = query.filter(Equipment.condition.ilike(f'%{condition_filter}%'))
    
    equipment = query.order_by(Equipment.date_posted.desc()).all()
    return render_template('equipment.html', equipment=equipment, 
                         category_filter=category_filter, condition_filter=condition_filter)

@app.route('/marketplace/crops')
def crop_listings():
    from models import CropListing
    
    crop_filter = request.args.get('crop', '')
    location_filter = request.args.get('location', '')
    
    query = CropListing.query.filter_by(is_available=True)
    
    if crop_filter:
        query = query.filter(CropListing.crop_name.ilike(f'%{crop_filter}%'))
    if location_filter:
        query = query.filter(CropListing.location.ilike(f'%{location_filter}%'))
    
    listings = query.order_by(CropListing.date_posted.desc()).all()
    return render_template('crop_listings.html', listings=listings, 
                         crop_filter=crop_filter, location_filter=location_filter)

@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('base.html'), 500
