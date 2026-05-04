"""Crop Recommendation Routes"""
from flask import Blueprint, render_template, request, jsonify
import numpy as np
import os
from utils.helpers import load_model, get_crop_harvest_info

recommendation_bp = Blueprint('recommendation', __name__)

# Rule-based recommendation fallback
CROP_RULES = {
    ('Sandy', 'low'): ['groundnut', 'jowar', 'ragi', 'sunflower'],
    ('Sandy', 'medium'): ['groundnut', 'maize', 'sunflower', 'soybean'],
    ('Sandy', 'high'): ['maize', 'sugarcane', 'banana'],
    ('Loamy', 'low'): ['wheat', 'jowar', 'ragi', 'groundnut'],
    ('Loamy', 'medium'): ['wheat', 'maize', 'soybean', 'onion'],
    ('Loamy', 'high'): ['rice', 'sugarcane', 'banana', 'tomato'],
    ('Clay', 'low'): ['jowar', 'ragi', 'cotton'],
    ('Clay', 'medium'): ['rice', 'cotton', 'soybean'],
    ('Clay', 'high'): ['rice', 'sugarcane', 'jute'],
    ('Black', 'low'): ['cotton', 'jowar', 'groundnut'],
    ('Black', 'medium'): ['cotton', 'soybean', 'wheat'],
    ('Black', 'high'): ['cotton', 'sugarcane', 'rice'],
    ('Red', 'low'): ['groundnut', 'ragi', 'millets'],
    ('Red', 'medium'): ['groundnut', 'maize', 'ragi'],
    ('Red', 'high'): ['rice', 'banana', 'sugarcane'],
    ('Alluvial', 'low'): ['wheat', 'rice', 'sugarcane'],
    ('Alluvial', 'medium'): ['rice', 'wheat', 'maize', 'potato'],
    ('Alluvial', 'high'): ['rice', 'sugarcane', 'banana', 'jute'],
}

def get_rainfall_category(rainfall_mm):
    if rainfall_mm < 500:
        return 'low'
    elif rainfall_mm < 1200:
        return 'medium'
    else:
        return 'high'

@recommendation_bp.route('/recommend-crop', methods=['GET', 'POST'])
def recommend_crop():
    if request.method == 'GET':
        return render_template('recommend_crop.html')
    
    try:
        nitrogen = float(request.form.get('nitrogen', 80))
        phosphorus = float(request.form.get('phosphorus', 40))
        potassium = float(request.form.get('potassium', 40))
        temperature = float(request.form.get('temperature', 25))
        humidity = float(request.form.get('humidity', 70))
        ph = float(request.form.get('ph', 6.5))
        rainfall = float(request.form.get('rainfall', 800))
        soil_type = request.form.get('soil_type', 'Loamy')
        
        # Try ML model first
        model = load_model(os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            'models', 'crop_recommendation_model.pkl'))
        label_encoder = load_model(os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            'models', 'label_encoder.pkl'))
        
        recommendations = []
        
        if model and label_encoder:
            features = np.array([[nitrogen, phosphorus, potassium, 
                                   temperature, humidity, ph, rainfall]])
            prediction = model.predict(features)[0]
            
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(features)[0]
                top_indices = np.argsort(proba)[::-1][:5]
                for idx in top_indices:
                    crop = label_encoder.inverse_transform([idx])[0]
                    conf = proba[idx] * 100
                    if conf > 5:
                        harvest = get_crop_harvest_info(crop)
                        recommendations.append({
                            'crop': crop.title(),
                            'confidence': round(conf, 1),
                            'season': harvest.get('season', 'N/A'),
                            'days_to_harvest': harvest.get('days', 120),
                            'sow_time': harvest.get('sow', 'N/A'),
                            'harvest_time': harvest.get('harvest', 'N/A'),
                        })
            else:
                harvest = get_crop_harvest_info(prediction)
                recommendations.append({
                    'crop': prediction.title(),
                    'confidence': 85.0,
                    'season': harvest.get('season', 'N/A'),
                    'days_to_harvest': harvest.get('days', 120),
                    'sow_time': harvest.get('sow', 'N/A'),
                    'harvest_time': harvest.get('harvest', 'N/A'),
                })
        else:
            # Rule-based fallback
            rain_cat = get_rainfall_category(rainfall)
            key = (soil_type, rain_cat)
            crops = CROP_RULES.get(key, CROP_RULES.get((soil_type, 'medium'), 
                                   ['rice', 'wheat', 'maize', 'jowar']))
            
            for i, crop in enumerate(crops[:5]):
                harvest = get_crop_harvest_info(crop)
                confidence = 90 - (i * 10)
                recommendations.append({
                    'crop': crop.title(),
                    'confidence': confidence,
                    'season': harvest.get('season', 'N/A'),
                    'days_to_harvest': harvest.get('days', 120),
                    'sow_time': harvest.get('sow', 'N/A'),
                    'harvest_time': harvest.get('harvest', 'N/A'),
                })
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True, 'recommendations': recommendations})
        
        return render_template('recommend_crop.html', 
                               recommendations=recommendations,
                               form_data={
                                   'nitrogen': nitrogen, 'phosphorus': phosphorus,
                                   'potassium': potassium, 'temperature': temperature,
                                   'humidity': humidity, 'ph': ph,
                                   'rainfall': rainfall, 'soil_type': soil_type
                               })
    except Exception as e:
        return render_template('recommend_crop.html', error=str(e))

@recommendation_bp.route('/harvesting-info/<crop_name>')
def harvesting_info(crop_name):
    """Get harvesting info for a specific crop"""
    info = get_crop_harvest_info(crop_name)
    return jsonify({'success': True, 'crop': crop_name, 'info': info})
