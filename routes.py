from flask import render_template, request, jsonify, flash, redirect, url_for
from datetime import datetime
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

# AI Assistant Route
@app.route('/ai-chat', methods=['POST'])
def ai_chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # AI response logic
        ai_response = get_ai_response(user_message)
        
        return jsonify({
            'response': ai_response,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': 'Sorry, I encountered an error. Please try again.'}), 500

def get_ai_response(message):
    """Generate AI response based on user message"""
    message_lower = message.lower()
    
    # Crop advice responses
    if any(word in message_lower for word in ['crop', 'plant', 'grow', 'season', 'when']):
        if 'season' in message_lower or 'when' in message_lower:
            return """Based on your location and current season, here are some recommendations:

🌱 **Spring (March-May)**: Plant tomatoes, corn, beans, and squash
🌞 **Summer (June-Aug)**: Focus on lettuce, spinach, and root vegetables
🍂 **Fall (Sep-Nov)**: Perfect for winter wheat, cover crops
❄️ **Winter (Dec-Feb)**: Plan and prepare for next season

Would you like specific advice for your region?"""
        
        elif any(word in message_lower for word in ['best', 'profitable', 'recommend']):
            return """Here are some profitable and reliable crops to consider:

💰 **High-Profit Crops**: Tomatoes, herbs, specialty lettuce, berries
🌾 **Staple Crops**: Corn, wheat, soybeans (good for large areas)
🥬 **Quick Returns**: Radishes, spinach, green onions (45-60 days)
🍓 **Long-term**: Fruit trees, asparagus (investment crops)

Consider your climate, soil type, and local market demand!"""
        
        else:
            return """I can help you choose the right crops! Please tell me:

📍 Your location/climate zone
🌡️ Current season
📏 Available farming area
💡 Your experience level
🎯 Goals (profit, food, hobby)

This will help me give you personalized crop recommendations!"""
    
    # Disease and pest identification
    elif any(word in message_lower for word in ['disease', 'pest', 'bug', 'insect', 'sick', 'problem', 'yellow', 'spots', 'dying']):
        if any(word in message_lower for word in ['identify', 'what', 'help', 'spots', 'yellow']):
            return """To help identify plant problems, look for these signs:

🦠 **Common Diseases**:
- Yellow/brown spots on leaves (fungal infections)
- Wilting despite moist soil (root rot)
- White powdery coating (powdery mildew)
- Dark/black spots (bacterial blight)

🐛 **Common Pests**:
- Small holes in leaves (caterpillars/beetles)
- Sticky honeydew on leaves (aphids)
- Webs on plants (spider mites)
- Chewed leaf edges (slugs/snails)

Can you describe the specific symptoms you're seeing?"""
        
        else:
            return """I can help with disease and pest management! Common solutions:

🌿 **Organic Prevention**:
- Crop rotation every season
- Companion planting (marigolds, basil)
- Proper spacing for air circulation
- Regular inspection

🛡️ **Treatment Options**:
- Neem oil for most pests
- Copper fungicide for diseases
- Beneficial insects (ladybugs, lacewings)
- Remove affected plant parts

What specific problem are you dealing with?"""
    
    # Weather and farming
    elif any(word in message_lower for word in ['weather', 'rain', 'drought', 'temperature', 'frost', 'water']):
        return """Weather is crucial for farming success! Here's how to adapt:

☔ **Rainy Season**:
- Ensure good drainage
- Watch for fungal diseases
- Delay planting if soil is too wet

🌞 **Hot/Dry Weather**:
- Water early morning or evening
- Use mulch to retain moisture
- Consider drought-resistant varieties

❄️ **Cold Protection**:
- Use row covers for frost protection
- Plant cold-hardy varieties
- Time planting after last frost date

Would you like specific weather-based recommendations for your crops?"""
    
    # Market and pricing
    elif any(word in message_lower for word in ['price', 'market', 'sell', 'profit', 'money', 'cost']):
        return """Smart farming is also about smart marketing! 💰

📊 **Check Our Marketplace** for current crop prices and trends

💡 **Pricing Tips**:
- Local farmers markets often pay premium prices
- Direct-to-consumer sales increase profits
- Specialty/organic crops command higher prices
- Consider value-added products (jams, pickles)

📈 **Market Research**:
- Check seasonal demand patterns
- Find local restaurants/stores as buyers
- Join farmer cooperatives for better prices

What crops are you looking to sell?"""
    
    # Equipment and tools
    elif any(word in message_lower for word in ['equipment', 'tractor', 'tool', 'machinery', 'buy', 'sell']):
        return """Check out our **Equipment Marketplace** for farming tools! 🚜

🔧 **Essential Tools for New Farmers**:
- Quality hand tools (hoe, rake, shovel)
- Irrigation system or hoses
- Soil pH meter
- Basic tractor for larger operations

💰 **Buying Tips**:
- Start with used equipment to save costs
- Maintain tools properly for longevity
- Consider renting for occasional use
- Join local farmer groups for shared equipment

Browse our marketplace for current equipment listings!"""
    
    # General farming advice
    elif any(word in message_lower for word in ['start', 'begin', 'new', 'beginner', 'help']):
        return """Welcome to farming! Here's how to get started: 🌱

📋 **Step 1: Planning**
- Choose your farming goals
- Test your soil
- Plan your layout

🌾 **Step 2: Start Small**
- Begin with easy crops (radishes, lettuce)
- Learn as you grow
- Keep detailed records

📚 **Step 3: Keep Learning**
- Use our crop guides
- Connect with local farmers
- Join farming communities

What specific area would you like help with first?"""
    
    # Default response for unmatched queries
    else:
        return """I'm here to help with all your farming questions! I can assist with:

🌱 Crop selection and planting advice
🦠 Disease and pest identification
🌤️ Weather-based farming decisions
💰 Market prices and profitability
🚜 Equipment recommendations
📚 General farming guidance

Feel free to ask me anything about farming, or use the quick action buttons below for common questions!"""
