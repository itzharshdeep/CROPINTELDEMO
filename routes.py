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

@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('base.html'), 500
