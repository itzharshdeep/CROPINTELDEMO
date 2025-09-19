from flask import render_template, request, jsonify, flash, redirect, url_for, session
from werkzeug.utils import secure_filename
from PIL import Image
from datetime import datetime
from app import app, db
from models import User, TreePlanting
from data import CROP_DATA, DISEASE_DATA, PEST_DATA, get_weather_data, predict_crop_yield
import logging
import os
import uuid


# File upload helper functions
def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def save_tree_photo(file):
    """Save uploaded tree photo and return filename"""
    if file and allowed_file(file.filename):
        # Generate unique filename with .jpg extension (since we convert to JPEG)
        unique_filename = f"{uuid.uuid4().hex}.jpg"
        
        # Ensure upload directory exists
        upload_path = app.config['UPLOAD_FOLDER']
        os.makedirs(upload_path, exist_ok=True)
        
        file_path = os.path.join(upload_path, unique_filename)
        
        # Save and resize image
        try:
            image = Image.open(file)
            
            # Security: Check image dimensions to prevent decompression bombs
            if image.width > 8000 or image.height > 8000:
                logging.warning(f"Image too large: {image.width}x{image.height}")
                return None
            
            # Convert to RGB if necessary (handles transparency)
            if image.mode in ('RGBA', 'LA', 'P'):
                # Create white background for transparency
                rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                rgb_image.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = rgb_image
            
            # Resize to max 1200x1200 while maintaining aspect ratio
            image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
            image.save(file_path, 'JPEG', quality=85, optimize=True)
            
            return unique_filename
        except Image.DecompressionBombError:
            logging.error("Decompression bomb detected in uploaded image")
            return None
        except Exception as e:
            logging.error(f"Error processing image: {e}")
            return None
    return None


def get_or_create_user(username, email):
    """Get existing user or create new one with proper validation"""
    # First check if exact username and email combination exists
    user = User.query.filter_by(username=username, email=email).first()
    if user:
        return user
    
    # Check if username exists with different email
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        raise ValueError(f"Username '{username}' is already taken by another user")
    
    # Check if email exists with different username
    existing_email = User.query.filter_by(email=email).first()
    if existing_email:
        raise ValueError(f"Email '{email}' is already registered with username '{existing_email.username}'")
    
    # Create new user with proper password hash
    from werkzeug.security import generate_password_hash
    random_password = f"demo_user_{uuid.uuid4().hex[:8]}"
    user = User(
        username=username, 
        email=email, 
        password_hash=generate_password_hash(random_password)
    )
    db.session.add(user)
    db.session.commit()
    return user

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/crops')
def crops():
    search_term = request.args.get('search', '').lower()
    selected_category = request.args.get('category', '')
    
    filtered_crops = CROP_DATA
    
    # Filter by search term
    if search_term:
        filtered_crops = {k: v for k, v in filtered_crops.items() 
                         if search_term in k.lower() or 
                            search_term in v.get('description', '').lower() or
                            search_term in v.get('benefits', '').lower() or
                            search_term in v.get('medical_uses', '').lower() or
                            search_term in v.get('nutritional_info', '').lower()}
    
    # Filter by category
    if selected_category:
        filtered_crops = {k: v for k, v in filtered_crops.items() 
                         if v.get('category') == selected_category}
    
    # Calculate statistics
    all_crops = CROP_DATA
    fruit_trees_count = sum(1 for v in all_crops.values() if v.get('category') == 'fruit_tree')
    herbs_count = sum(1 for v in all_crops.values() if v.get('category') == 'medicinal_herb')
    grains_count = sum(1 for v in all_crops.values() if v.get('category') in ['grain_legume', 'vegetable'])
    
    return render_template('crops.html', 
                         crops=filtered_crops, 
                         search_term=search_term,
                         selected_category=selected_category,
                         fruit_trees_count=fruit_trees_count,
                         herbs_count=herbs_count,
                         grains_count=grains_count)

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


# Green Heroes - Tree Planting Routes
@app.route('/green-heroes')
def green_heroes():
    """Green Heroes landing page"""
    # Get top 10 users for preview
    top_users = db.session.query(User, db.func.sum(TreePlanting.points_awarded).label('total_points')) \
        .join(TreePlanting) \
        .group_by(User.id) \
        .order_by(db.func.sum(TreePlanting.points_awarded).desc()) \
        .limit(5).all()
    
    # Recent tree plantings
    recent_plantings = TreePlanting.query.order_by(TreePlanting.planted_at.desc()).limit(6).all()
    
    return render_template('green_heroes.html', top_users=top_users, recent_plantings=recent_plantings)


@app.route('/plant-tree', methods=['GET', 'POST'])
def plant_tree():
    """Tree planting page with photo upload"""
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        tree_type = request.form.get('tree_type', '').strip()
        location = request.form.get('location', '').strip()
        description = request.form.get('description', '').strip()
        
        # Validate required fields
        if not all([username, email, tree_type, location]):
            flash('Please fill in all required fields', 'error')
            return render_template('plant_tree.html')
        
        # Check if photo was uploaded
        if 'tree_photo' not in request.files:
            flash('Please upload a photo of your planted tree', 'error')
            return render_template('plant_tree.html')
        
        file = request.files['tree_photo']
        if file.filename == '':
            flash('Please select a photo to upload', 'error')
            return render_template('plant_tree.html')
        
        # Save photo
        filename = save_tree_photo(file)
        if not filename:
            flash('Invalid photo or photo too large. Please upload JPG, PNG, GIF, or WebP images under 8000x8000 pixels.', 'error')
            return render_template('plant_tree.html')
        
        try:
            # Get or create user
            user = get_or_create_user(username, email)
            
            # Create tree planting record
            tree_planting = TreePlanting(
                user_id=user.id,
                tree_type=tree_type,
                location=location,
                photo_filename=filename,
                description=description,
                points_awarded=100
            )
            
            db.session.add(tree_planting)
            db.session.commit()
            
            flash(f'🌳 Congratulations! You\'ve earned 100 points for planting a {tree_type}!', 'success')
            return redirect(url_for('green_heroes'))
            
        except ValueError as e:
            # Handle user validation errors
            db.session.rollback()
            flash(str(e), 'error')
        except Exception as e:
            logging.error(f"Error saving tree planting: {e}")
            db.session.rollback()
            flash('Error saving your tree planting. Please try again.', 'error')
    
    return render_template('plant_tree.html')


@app.route('/leaderboard')
def leaderboard():
    """Global leaderboard of green heroes"""
    # Get all users with their tree planting stats
    users_stats = db.session.query(
        User,
        db.func.count(TreePlanting.id).label('trees_count'),
        db.func.sum(TreePlanting.points_awarded).label('total_points')
    ).outerjoin(TreePlanting) \
     .group_by(User.id) \
     .having(db.func.count(TreePlanting.id) > 0) \
     .order_by(db.func.sum(TreePlanting.points_awarded).desc()) \
     .all()
    
    # Recent achievements
    recent_plantings = TreePlanting.query.order_by(TreePlanting.planted_at.desc()).limit(10).all()
    
    return render_template('leaderboard.html', users_stats=users_stats, recent_plantings=recent_plantings)


@app.route('/tree-gallery')
def tree_gallery():
    """Gallery of all planted trees"""
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    plantings = TreePlanting.query.order_by(TreePlanting.planted_at.desc()) \
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('tree_gallery.html', plantings=plantings)


@app.route('/uploads/trees/<filename>')
def uploaded_tree_photo(filename):
    """Serve uploaded tree photos"""
    from flask import send_from_directory
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
