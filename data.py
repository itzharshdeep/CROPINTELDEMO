import requests
import os
import logging
from datetime import datetime

# Crop information database
CROP_DATA = {
    'wheat': {
        'description': 'Wheat is a cereal grain that is a staple food worldwide.',
        'planting_season': 'Fall/Winter',
        'harvest_time': '90-120 days',
        'care_instructions': 'Plant in well-drained soil. Water regularly but avoid overwatering. Fertilize during growing season.',
        'soil_type': 'Loamy, well-drained',
        'temperature': '15-25°C optimal',
        'water_needs': 'Moderate',
        'category': 'grain_legume',
        'benefits': 'Energy source, B vitamins, fiber for digestive health',
        'nutritional_info': 'High in carbohydrates, protein, B vitamins, iron, magnesium'
    },
    'corn': {
        'description': 'Corn is a cereal crop that is grown worldwide for food, livestock feed, and industrial uses.',
        'planting_season': 'Spring',
        'harvest_time': '60-100 days',
        'care_instructions': 'Plant after last frost. Needs full sun and regular watering. Side-dress with nitrogen fertilizer.',
        'soil_type': 'Rich, well-drained',
        'temperature': '18-27°C optimal',
        'water_needs': 'High',
        'category': 'grain_legume',
        'benefits': 'Energy source, eye health, antioxidants',
        'nutritional_info': 'High in carbohydrates, vitamin C, magnesium, antioxidants (lutein, zeaxanthin)'
    },
    'rice': {
        'description': 'Rice is a cereal grain and staple food for over half of the world\'s population.',
        'planting_season': 'Spring/Summer',
        'harvest_time': '105-150 days',
        'care_instructions': 'Requires flooded fields or consistent moisture. Plant in warm weather. Harvest when grains are golden.',
        'soil_type': 'Clay or clay loam',
        'temperature': '20-35°C optimal',
        'water_needs': 'Very high',
        'category': 'grain_legume',
        'benefits': 'Quick energy, easy digestion, gluten-free option',
        'nutritional_info': 'High in carbohydrates, B vitamins, manganese, selenium'
    },
    'tomatoes': {
        'description': 'Tomatoes are versatile fruits used in cooking worldwide.',
        'planting_season': 'Spring',
        'harvest_time': '65-85 days',
        'care_instructions': 'Start indoors 6-8 weeks before last frost. Transplant after danger of frost passes. Stake tall varieties.',
        'soil_type': 'Rich, well-drained',
        'temperature': '18-24°C optimal',
        'water_needs': 'Moderate to high',
        'category': 'vegetable',
        'benefits': 'Heart health, skin protection, cancer prevention',
        'nutritional_info': 'High in lycopene, vitamin C, potassium, folate'
    },
    'potatoes': {
        'description': 'Potatoes are starchy tubers that are a major food crop worldwide.',
        'planting_season': 'Early Spring',
        'harvest_time': '70-120 days',
        'care_instructions': 'Plant in loose, well-drained soil. Hill soil around plants as they grow. Water regularly.',
        'soil_type': 'Loose, well-drained',
        'temperature': '15-20°C optimal',
        'water_needs': 'Moderate',
        'category': 'vegetable',
        'benefits': 'Energy source, potassium for heart health, vitamin C',
        'nutritional_info': 'High in potassium, vitamin C, vitamin B6, fiber'
    },
    'soybeans': {
        'description': 'Soybeans are legumes rich in protein and oil, used for food and animal feed.',
        'planting_season': 'Late Spring',
        'harvest_time': '90-150 days',
        'care_instructions': 'Plant after soil warms to 15°C. Inoculate seeds with rhizobia bacteria. Avoid overwatering.',
        'soil_type': 'Well-drained, fertile',
        'temperature': '20-30°C optimal',
        'water_needs': 'Moderate',
        'category': 'grain_legume',
        'benefits': 'High protein content, heart health, bone health',
        'nutritional_info': 'Rich in protein, fiber, folate, vitamin K, iron'
    },
    
    # FRUIT TREES
    'apple': {
        'description': 'Apple trees produce nutritious fruits packed with antioxidants and fiber.',
        'planting_season': 'Fall or Early Spring',
        'harvest_time': '2-4 years (mature tree: Aug-Oct)',
        'care_instructions': 'Plant in full sun, prune annually in winter, thin fruits for better quality. Cross-pollination improves yield.',
        'soil_type': 'Well-drained, slightly acidic (pH 6.0-7.0)',
        'temperature': '7-18°C optimal growing, needs winter chill',
        'water_needs': 'Moderate, deep watering',
        'category': 'fruit_tree',
        'benefits': 'Heart health, digestive health, weight management, blood sugar control',
        'nutritional_info': 'High in fiber, vitamin C, potassium, antioxidants (quercetin, catechin)',
        'medical_uses': 'Supports cardiovascular health, aids digestion, may reduce cholesterol levels, antioxidant properties help fight inflammation'
    },
    'orange': {
        'description': 'Orange trees produce vitamin C-rich citrus fruits with powerful immune-boosting properties.',
        'planting_season': 'Spring',
        'harvest_time': '3-4 years (mature tree: Dec-Apr)',
        'care_instructions': 'Needs full sun, protect from frost, regular fertilization. Prune for shape and air circulation.',
        'soil_type': 'Well-drained, slightly acidic to neutral (pH 6.0-7.5)',
        'temperature': '15-30°C optimal, frost sensitive',
        'water_needs': 'High, consistent moisture',
        'category': 'fruit_tree',
        'benefits': 'Immune system boost, skin health, iron absorption, heart health',
        'nutritional_info': 'Extremely high in vitamin C, folate, fiber, potassium, calcium',
        'medical_uses': 'Prevents scurvy, boosts immune function, supports collagen production, may reduce blood pressure and cholesterol'
    },
    'mango': {
        'description': 'Mango trees produce tropical fruits rich in vitamins and antioxidants.',
        'planting_season': 'Spring (warm climates)',
        'harvest_time': '3-5 years (mature tree: Apr-Aug)',
        'care_instructions': 'Requires warm climate, full sun, minimal pruning. Protect young trees from wind.',
        'soil_type': 'Well-drained, sandy loam (pH 5.5-7.5)',
        'temperature': '24-30°C optimal, frost intolerant',
        'water_needs': 'Moderate to high, reduce during flowering',
        'category': 'fruit_tree',
        'benefits': 'Eye health, immune support, digestive health, skin health',
        'nutritional_info': 'High in vitamin A, vitamin C, folate, fiber, potassium',
        'medical_uses': 'Supports vision health with beta-carotene, aids digestion with enzymes, anti-inflammatory properties, may help regulate blood sugar'
    },
    'lemon': {
        'description': 'Lemon trees produce citrus fruits with exceptional vitamin C content and antibacterial properties.',
        'planting_season': 'Spring',
        'harvest_time': '2-3 years (mature tree: year-round)',
        'care_instructions': 'Full sun, regular watering, monthly fertilization. Prune dead or crossing branches.',
        'soil_type': 'Well-drained, slightly acidic (pH 5.5-6.5)',
        'temperature': '15-30°C optimal, some frost tolerance',
        'water_needs': 'Moderate to high, consistent moisture',
        'category': 'fruit_tree',
        'benefits': 'Detoxification, immune support, weight loss aid, digestive health',
        'nutritional_info': 'Very high in vitamin C, citric acid, fiber, potassium',
        'medical_uses': 'Natural detoxifier, aids digestion, antibacterial properties, supports kidney health, may help prevent kidney stones'
    },
    'avocado': {
        'description': 'Avocado trees produce nutrient-dense fruits with healthy monounsaturated fats.',
        'planting_season': 'Spring',
        'harvest_time': '3-6 years (mature tree: varies by variety)',
        'care_instructions': 'Well-drained soil essential, regular watering, wind protection. Some varieties need cross-pollination.',
        'soil_type': 'Well-drained, slightly acidic (pH 6.0-6.5)',
        'temperature': '20-25°C optimal, frost sensitive',
        'water_needs': 'Moderate, avoid waterlogging',
        'category': 'fruit_tree',
        'benefits': 'Heart health, nutrient absorption, eye health, brain function',
        'nutritional_info': 'High in monounsaturated fats, fiber, potassium, vitamin K, folate',
        'medical_uses': 'Supports cardiovascular health, aids nutrient absorption, anti-inflammatory properties, may help reduce cholesterol'
    },
    'cherry': {
        'description': 'Cherry trees produce antioxidant-rich fruits with anti-inflammatory compounds.',
        'planting_season': 'Fall or Early Spring',
        'harvest_time': '3-4 years (mature tree: Jun-Jul)',
        'care_instructions': 'Full sun, good air circulation, winter chill required. Protect from birds during harvest.',
        'soil_type': 'Well-drained, fertile (pH 6.0-7.0)',
        'temperature': '7-16°C optimal, needs winter chill',
        'water_needs': 'Moderate, avoid overwatering',
        'category': 'fruit_tree',
        'benefits': 'Sleep improvement, inflammation reduction, exercise recovery, heart health',
        'nutritional_info': 'High in antioxidants, vitamin C, potassium, melatonin',
        'medical_uses': 'Natural sleep aid due to melatonin, reduces inflammation and pain, supports post-exercise recovery, may help with arthritis'
    },
    'fig': {
        'description': 'Fig trees produce sweet, mineral-rich fruits with digestive and bone health benefits.',
        'planting_season': 'Spring',
        'harvest_time': '2-3 years (mature tree: Jul-Oct)',
        'care_instructions': 'Full sun, minimal pruning, drought tolerant once established. Protect from extreme cold.',
        'soil_type': 'Well-drained, tolerates various soil types (pH 6.0-8.0)',
        'temperature': '15-25°C optimal, some cold tolerance',
        'water_needs': 'Low to moderate, drought tolerant',
        'category': 'fruit_tree',
        'benefits': 'Digestive health, bone health, blood pressure regulation, skin health',
        'nutritional_info': 'High in fiber, potassium, calcium, magnesium, antioxidants',
        'medical_uses': 'Aids digestion and constipation relief, supports bone health, may help regulate blood pressure and blood sugar'
    },
    
    # MEDICINAL HERBS
    'basil': {
        'description': 'Basil is an aromatic herb with powerful antioxidant and anti-inflammatory properties.',
        'planting_season': 'Spring (after last frost)',
        'harvest_time': '60-90 days (continuous harvest)',
        'care_instructions': 'Full sun, warm weather, pinch flowers to encourage leaf growth. Regular harvesting promotes growth.',
        'soil_type': 'Well-drained, fertile (pH 6.0-7.0)',
        'temperature': '18-25°C optimal, frost sensitive',
        'water_needs': 'Moderate, consistent moisture',
        'category': 'medicinal_herb',
        'benefits': 'Anti-inflammatory, stress reduction, digestive health, immune support',
        'nutritional_info': 'Rich in vitamin K, manganese, vitamin A, magnesium',
        'medical_uses': 'Reduces inflammation, supports respiratory health, aids digestion, natural stress reliever, antibacterial properties, supports liver health'
    },
    'turmeric': {
        'description': 'Turmeric is a golden-colored rhizome with powerful anti-inflammatory and antioxidant compounds.',
        'planting_season': 'Spring (warm climates)',
        'harvest_time': '8-12 months',
        'care_instructions': 'Warm, humid conditions, partial shade, rich organic soil. Harvest rhizomes before first frost.',
        'soil_type': 'Rich, well-drained, organic matter (pH 6.0-7.5)',
        'temperature': '20-30°C optimal, tropical/subtropical',
        'water_needs': 'High, consistent moisture',
        'category': 'medicinal_herb',
        'benefits': 'Anti-inflammatory, joint health, brain function, heart health',
        'nutritional_info': 'High in curcumin, manganese, iron, vitamin B6, fiber',
        'medical_uses': 'Powerful anti-inflammatory effects, supports joint health, may improve brain function, supports heart health, aids digestion, potential cancer-fighting properties'
    },
    'ginger': {
        'description': 'Ginger is a pungent rhizome known for its digestive and anti-nausea properties.',
        'planting_season': 'Spring (warm climates)',
        'harvest_time': '8-10 months',
        'care_instructions': 'Warm, humid conditions, partial shade, well-drained soil. Can be grown in containers.',
        'soil_type': 'Rich, well-drained, slightly acidic (pH 5.5-6.5)',
        'temperature': '22-25°C optimal, tropical/subtropical',
        'water_needs': 'High, consistent moisture but not waterlogged',
        'category': 'medicinal_herb',
        'benefits': 'Digestive health, nausea relief, anti-inflammatory, immune support',
        'nutritional_info': 'Contains gingerol, manganese, magnesium, vitamin B6',
        'medical_uses': 'Relieves nausea and motion sickness, aids digestion, reduces inflammation, supports immune system, may help with pain relief and arthritis'
    },
    'garlic': {
        'description': 'Garlic is a bulbous herb with potent antimicrobial and cardiovascular health benefits.',
        'planting_season': 'Fall (6-8 weeks before first frost)',
        'harvest_time': '8-9 months (mid-summer)',
        'care_instructions': 'Plant cloves pointed end up, full sun, stop watering when leaves yellow. Cure in dry, ventilated area.',
        'soil_type': 'Well-drained, fertile, loose (pH 6.0-7.0)',
        'temperature': '13-24°C growing, needs cold period',
        'water_needs': 'Moderate, reduce near harvest',
        'category': 'medicinal_herb',
        'benefits': 'Heart health, immune support, antimicrobial, blood pressure regulation',
        'nutritional_info': 'High in allicin, manganese, vitamin B6, vitamin C, selenium',
        'medical_uses': 'Supports cardiovascular health, natural antibiotic properties, boosts immune system, may help reduce blood pressure and cholesterol'
    },
    'aloe_vera': {
        'description': 'Aloe vera is a succulent plant renowned for its healing and soothing properties.',
        'planting_season': 'Spring',
        'harvest_time': 'Continuous (mature leaves 2+ years)',
        'care_instructions': 'Bright, indirect light, minimal watering, well-draining soil. Indoor/outdoor growing possible.',
        'soil_type': 'Sandy, well-drained, cactus mix (pH 7.0-8.5)',
        'temperature': '18-27°C optimal, frost sensitive',
        'water_needs': 'Low, water deeply but infrequently',
        'category': 'medicinal_herb',
        'benefits': 'Skin healing, burn treatment, digestive health, wound care',
        'nutritional_info': 'Contains vitamins A, C, E, amino acids, enzymes, minerals',
        'medical_uses': 'Treats burns and wounds, soothes skin irritation, aids digestion, anti-inflammatory properties, supports immune system, natural moisturizer'
    },
    'lavender': {
        'description': 'Lavender is an aromatic herb known for its calming and therapeutic properties.',
        'planting_season': 'Spring',
        'harvest_time': '90-120 days (flowers for best oil content)',
        'care_instructions': 'Full sun, minimal watering once established, prune after flowering. Excellent for borders and containers.',
        'soil_type': 'Well-drained, alkaline preferred (pH 7.0-8.0)',
        'temperature': '15-25°C optimal, cold hardy',
        'water_needs': 'Low, drought tolerant',
        'category': 'medicinal_herb',
        'benefits': 'Stress relief, sleep improvement, skin health, pain relief',
        'nutritional_info': 'Contains linalool, camphor, essential oils, tannins',
        'medical_uses': 'Natural sleep aid and anxiety reducer, antiseptic and anti-inflammatory for skin, pain relief, supports respiratory health, natural insect repellent'
    },
    'mint': {
        'description': 'Mint is a refreshing herb with digestive and respiratory health benefits.',
        'planting_season': 'Spring',
        'harvest_time': 'Continuous harvest (60-90 days to maturity)',
        'care_instructions': 'Partial shade to full sun, spreads rapidly so contain if needed. Regular harvesting encourages growth.',
        'soil_type': 'Moist, well-drained, fertile (pH 6.0-7.5)',
        'temperature': '15-25°C optimal, cold hardy',
        'water_needs': 'High, consistent moisture',
        'category': 'medicinal_herb',
        'benefits': 'Digestive health, respiratory support, fresh breath, mental clarity',
        'nutritional_info': 'High in vitamin A, vitamin C, manganese, folate',
        'medical_uses': 'Aids digestion and relieves stomach upset, supports respiratory health, natural breath freshener, may help with headaches and mental clarity'
    },
    'rosemary': {
        'description': 'Rosemary is an evergreen herb with antioxidant properties and cognitive benefits.',
        'planting_season': 'Spring',
        'harvest_time': 'Year-round (evergreen)',
        'care_instructions': 'Full sun, well-drained soil, drought tolerant. Light pruning after flowering to maintain shape.',
        'soil_type': 'Well-drained, sandy, alkaline (pH 7.0-8.0)',
        'temperature': '15-25°C optimal, moderately cold hardy',
        'water_needs': 'Low, drought tolerant once established',
        'category': 'medicinal_herb',
        'benefits': 'Memory enhancement, antioxidant protection, circulation improvement, hair health',
        'nutritional_info': 'Rich in antioxidants, vitamin C, vitamin A, folate',
        'medical_uses': 'Supports memory and cognitive function, improves circulation, antioxidant protection, supports hair growth, anti-inflammatory properties'
    },
    'thyme': {
        'description': 'Thyme is a small aromatic herb with powerful antimicrobial and respiratory benefits.',
        'planting_season': 'Spring',
        'harvest_time': 'Continuous (75-90 days to maturity)',
        'care_instructions': 'Full sun, well-drained soil, low maintenance. Divide every 3-4 years to maintain vigor.',
        'soil_type': 'Well-drained, sandy, alkaline (pH 7.0-8.0)',
        'temperature': '15-25°C optimal, cold hardy',
        'water_needs': 'Low, drought tolerant',
        'category': 'medicinal_herb',
        'benefits': 'Respiratory health, antimicrobial action, cough relief, immune support',
        'nutritional_info': 'High in thymol, vitamin C, vitamin A, manganese',
        'medical_uses': 'Natural cough suppressant, supports respiratory health, antimicrobial properties, aids digestion, may help with bronchitis and throat infections'
    },
    'oregano': {
        'description': 'Oregano is a pungent herb with strong antioxidant and antimicrobial properties.',
        'planting_season': 'Spring',
        'harvest_time': 'Continuous (80-90 days to maturity)',
        'care_instructions': 'Full sun, well-drained soil, pinch flowers to maintain leaf quality. Spreads readily.',
        'soil_type': 'Well-drained, slightly alkaline (pH 6.8-8.0)',
        'temperature': '15-25°C optimal, cold hardy',
        'water_needs': 'Low to moderate',
        'category': 'medicinal_herb',
        'benefits': 'Antimicrobial action, antioxidant protection, digestive health, respiratory support',
        'nutritional_info': 'High in antioxidants, vitamin K, manganese, vitamin E',
        'medical_uses': 'Natural antibiotic properties, supports digestive health, respiratory support, anti-inflammatory effects, may help fight infections'
    }
}

# Disease information database
DISEASE_DATA = {
    'wheat_rust': {
        'name': 'Wheat Rust',
        'description': 'Fungal disease causing orange-brown pustules on leaves and stems.',
        'symptoms': 'Orange-red pustules, yellowing leaves, reduced yield',
        'treatment': 'Apply fungicide, use resistant varieties, crop rotation',
        'affected_crops': ['wheat']
    },
    'corn_smut': {
        'name': 'Corn Smut',
        'description': 'Fungal disease causing large galls on corn plants.',
        'symptoms': 'Large, gray-black galls on ears, stalks, and leaves',
        'treatment': 'Remove infected plants, avoid high nitrogen fertilizer',
        'affected_crops': ['corn']
    },
    'late_blight': {
        'name': 'Late Blight',
        'description': 'Destructive disease affecting potatoes and tomatoes.',
        'symptoms': 'Dark spots on leaves, white mold on undersides, fruit rot',
        'treatment': 'Apply copper-based fungicide, improve air circulation',
        'affected_crops': ['tomatoes', 'potatoes']
    },
    'bacterial_wilt': {
        'name': 'Bacterial Wilt',
        'description': 'Bacterial infection causing wilting and plant death.',
        'symptoms': 'Sudden wilting, yellowing, plant collapse',
        'treatment': 'Remove infected plants, sterilize tools, crop rotation',
        'affected_crops': ['tomatoes', 'potatoes', 'soybeans']
    }
}

# Pest information database
PEST_DATA = {
    'aphids': {
        'name': 'Aphids',
        'description': 'Small, soft-bodied insects that feed on plant sap.',
        'damage': 'Stunted growth, yellowing leaves, sticky honeydew',
        'treatment': 'Insecticidal soap, neem oil, beneficial insects',
        'affected_crops': ['wheat', 'corn', 'tomatoes', 'potatoes', 'soybeans']
    },
    'corn_borer': {
        'name': 'Corn Borer',
        'description': 'Moth larvae that tunnel into corn stalks and ears.',
        'damage': 'Holes in stalks, broken plants, reduced yield',
        'treatment': 'Bt corn varieties, biological control, pheromone traps',
        'affected_crops': ['corn']
    },
    'colorado_beetle': {
        'name': 'Colorado Potato Beetle',
        'description': 'Striped beetles that feed on potato and tomato plants.',
        'damage': 'Defoliation, reduced tuber production',
        'treatment': 'Hand picking, row covers, beneficial nematodes',
        'affected_crops': ['potatoes', 'tomatoes']
    },
    'cutworms': {
        'name': 'Cutworms',
        'description': 'Caterpillars that cut through young plant stems at soil level.',
        'damage': 'Cut stems, destroyed seedlings',
        'treatment': 'Collar barriers, beneficial nematodes, evening inspection',
        'affected_crops': ['tomatoes', 'corn', 'wheat']
    }
}

def get_weather_data(location):
    """Get weather data for a location using OpenWeatherMap API"""
    api_key = os.getenv("WEATHER_API_KEY", "").strip()
    
    if not api_key:
        logging.warning("No weather API key provided")
        return {
            'error': 'Weather service unavailable - no API key configured',
            'location': location,
            'message': 'Please configure WEATHER_API_KEY environment variable'
        }
    
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return {
                'location': data['name'],
                'country': data['sys']['country'],
                'temperature': round(data['main']['temp']),
                'description': data['weather'][0]['description'].title(),
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
                'pressure': data['main']['pressure'],
                'feels_like': round(data['main']['feels_like']),
                'icon': data['weather'][0]['icon']
            }
        else:
            logging.error(f"Weather API error: {response.status_code}")
            return {
                'error': f'Could not find weather data for {location}',
                'location': location,
                'message': 'Please check the location name and try again'
            }
    except requests.exceptions.RequestException as e:
        logging.error(f"Weather API request failed: {e}")
        return {
            'error': 'Weather service temporarily unavailable',
            'location': location,
            'message': 'Please try again later'
        }

def predict_crop_yield(crop_type, location, season, area):
    """Simple crop yield prediction based on basic parameters"""
    if crop_type not in CROP_DATA:
        return {
            'error': f'Crop type "{crop_type}" not found in database',
            'suggestion': 'Please select from available crop types'
        }
    
    crop_info = CROP_DATA[crop_type]
    
    # Simple yield prediction logic based on crop type and area
    base_yields = {
        # Grains and Legumes
        'wheat': 3.2,      # tons per hectare
        'corn': 9.4,
        'rice': 4.6,
        'tomatoes': 25.0,
        'potatoes': 20.0,
        'soybeans': 2.8,
        
        # Fruit Trees (mature trees)
        'apple': 15.0,     # tons per hectare (mature orchard)
        'orange': 20.0,
        'mango': 12.0,
        'lemon': 18.0,
        'avocado': 8.0,
        'cherry': 6.0,
        'fig': 10.0,
        
        # Medicinal Herbs (fresh weight)
        'basil': 2.5,      # tons per hectare (fresh leaves)
        'turmeric': 25.0,  # tons per hectare (fresh rhizomes)
        'ginger': 20.0,    # tons per hectare (fresh rhizomes)
        'garlic': 8.0,     # tons per hectare (bulbs)
        'aloe_vera': 40.0, # tons per hectare (gel weight)
        'lavender': 1.5,   # tons per hectare (flowers)
        'mint': 3.0,       # tons per hectare (fresh leaves)
        'rosemary': 2.0,   # tons per hectare (fresh)
        'thyme': 1.8,      # tons per hectare (fresh)
        'oregano': 2.2     # tons per hectare (fresh)
    }
    
    base_yield = base_yields.get(crop_type, 5.0)
    
    # Season factor (simplified)
    season_factors = {
        'spring': 1.0,
        'summer': 1.1,
        'fall': 0.9,
        'winter': 0.8
    }
    
    season_factor = season_factors.get(season.lower(), 1.0)
    
    # Calculate estimated yield
    estimated_yield_per_hectare = base_yield * season_factor
    total_estimated_yield = estimated_yield_per_hectare * area
    
    return {
        'crop_type': crop_type.title(),
        'location': location,
        'season': season.title(),
        'area': area,
        'estimated_yield_per_hectare': round(estimated_yield_per_hectare, 2),
        'total_estimated_yield': round(total_estimated_yield, 2),
        'unit': 'tons',
        'confidence': 'Medium',
        'notes': f'Estimate based on {crop_info["harvest_time"]} growing period for {season} planting.',
        'recommendations': [
            f'Optimal temperature: {crop_info["temperature"]}',
            f'Soil type: {crop_info["soil_type"]}',
            f'Water needs: {crop_info["water_needs"]}',
            'Monitor weather conditions regularly',
            'Consider local soil testing for better accuracy'
        ]
    }
