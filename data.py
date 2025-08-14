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
        'water_needs': 'Moderate'
    },
    'corn': {
        'description': 'Corn is a cereal crop that is grown worldwide for food, livestock feed, and industrial uses.',
        'planting_season': 'Spring',
        'harvest_time': '60-100 days',
        'care_instructions': 'Plant after last frost. Needs full sun and regular watering. Side-dress with nitrogen fertilizer.',
        'soil_type': 'Rich, well-drained',
        'temperature': '18-27°C optimal',
        'water_needs': 'High'
    },
    'rice': {
        'description': 'Rice is a cereal grain and staple food for over half of the world\'s population.',
        'planting_season': 'Spring/Summer',
        'harvest_time': '105-150 days',
        'care_instructions': 'Requires flooded fields or consistent moisture. Plant in warm weather. Harvest when grains are golden.',
        'soil_type': 'Clay or clay loam',
        'temperature': '20-35°C optimal',
        'water_needs': 'Very high'
    },
    'tomatoes': {
        'description': 'Tomatoes are versatile fruits used in cooking worldwide.',
        'planting_season': 'Spring',
        'harvest_time': '65-85 days',
        'care_instructions': 'Start indoors 6-8 weeks before last frost. Transplant after danger of frost passes. Stake tall varieties.',
        'soil_type': 'Rich, well-drained',
        'temperature': '18-24°C optimal',
        'water_needs': 'Moderate to high'
    },
    'potatoes': {
        'description': 'Potatoes are starchy tubers that are a major food crop worldwide.',
        'planting_season': 'Early Spring',
        'harvest_time': '70-120 days',
        'care_instructions': 'Plant in loose, well-drained soil. Hill soil around plants as they grow. Water regularly.',
        'soil_type': 'Loose, well-drained',
        'temperature': '15-20°C optimal',
        'water_needs': 'Moderate'
    },
    'soybeans': {
        'description': 'Soybeans are legumes rich in protein and oil, used for food and animal feed.',
        'planting_season': 'Late Spring',
        'harvest_time': '90-150 days',
        'care_instructions': 'Plant after soil warms to 15°C. Inoculate seeds with rhizobia bacteria. Avoid overwatering.',
        'soil_type': 'Well-drained, fertile',
        'temperature': '20-30°C optimal',
        'water_needs': 'Moderate'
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
        'wheat': 3.2,      # tons per hectare
        'corn': 9.4,
        'rice': 4.6,
        'tomatoes': 25.0,
        'potatoes': 20.0,
        'soybeans': 2.8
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
