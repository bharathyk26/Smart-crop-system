"""Crop Profit Prediction Routes"""
from flask import Blueprint, render_template, request, jsonify, session
import numpy as np
import os
import joblib
from utils.helpers import (load_model, get_crop_harvest_info, 
                            calculate_profit_estimate, get_soil_encoding)

prediction_bp = Blueprint('prediction', __name__)

# Average costs per acre (INR) for different crops
CROP_COSTS = {
    'rice': 15000, 'wheat': 12000, 'maize': 10000, 'cotton': 20000,
    'sugarcane': 25000, 'tomato': 30000, 'potato': 25000, 'onion': 20000,
    'groundnut': 15000, 'soybean': 12000, 'jowar': 8000, 'ragi': 8000,
    'sunflower': 10000, 'banana': 40000, 'mango': 20000
}

# Average yield per acre (kg)
CROP_YIELD = {
    'rice': 1800, 'wheat': 1500, 'maize': 2000, 'cotton': 800,
    'sugarcane': 35000, 'tomato': 8000, 'potato': 6000, 'onion': 5000,
    'groundnut': 1200, 'soybean': 1000, 'jowar': 1000, 'ragi': 1200,
    'sunflower': 800, 'banana': 20000, 'mango': 5000
}

# Average market price per kg (INR)
CROP_PRICES = {
    'rice': 20, 'wheat': 22, 'maize': 15, 'cotton': 55,
    'sugarcane': 3, 'tomato': 12, 'potato': 10, 'onion': 15,
    'groundnut': 45, 'soybean': 40, 'jowar': 18, 'ragi': 22,
    'sunflower': 48, 'banana': 8, 'mango': 30
}

@prediction_bp.route('/predict-profit', methods=['GET', 'POST'])
def predict_profit():
    if request.method == 'GET':
        crops = list(CROP_COSTS.keys())
        return render_template('predict_profit.html', crops=crops)
    
    try:
        # Get form data
        crop_name = request.form.get('crop_name', '').lower().strip()
        land_size = float(request.form.get('land_size', 1))
        soil_type = request.form.get('soil_type', 'Loamy')
        rainfall = float(request.form.get('rainfall', 800))
        nitrogen = float(request.form.get('nitrogen', 80))
        phosphorus = float(request.form.get('phosphorus', 40))
        potassium = float(request.form.get('potassium', 40))
        
        # Load ML model if available
        model = load_model(os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                        'models', 'profit_prediction_model.pkl'))
        scaler = load_model(os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                         'models', 'scaler.pkl'))
        
        soil_encoding = get_soil_encoding()
        soil_encoded = soil_encoding.get(soil_type, 1)
        
        if model and scaler:
            # Use ML model
            features = np.array([[nitrogen, phosphorus, potassium, 
                                   rainfall, soil_encoded, land_size]])
            features_scaled = scaler.transform(features)
            predicted_yield = model.predict(features_scaled)[0]
            yield_per_acre = predicted_yield / land_size if land_size > 0 else predicted_yield
        else:
            # Use heuristic calculation
            base_yield = CROP_YIELD.get(crop_name, 1500)
            rainfall_factor = min(max(rainfall / 800, 0.7), 1.3)
            nutrient_factor = min((nitrogen + phosphorus + potassium) / 200, 1.2)
            yield_per_acre = base_yield * rainfall_factor * nutrient_factor
        
        # Get market price and costs
        price_per_kg = CROP_PRICES.get(crop_name, 20)
        cost_per_acre = CROP_COSTS.get(crop_name, 15000)
        
        # Calculate profit
        result = calculate_profit_estimate(
            crop_name, land_size, yield_per_acre, price_per_kg, cost_per_acre
        )
        
        # Add harvest info
        harvest_info = get_crop_harvest_info(crop_name)
        result['harvest_info'] = harvest_info
        result['crop_name'] = crop_name.title()
        result['land_size'] = land_size
        result['soil_type'] = soil_type
        result['rainfall'] = rainfall
        result['price_per_kg'] = price_per_kg
        result['cost_per_acre'] = cost_per_acre
        
        # Profit status
        if result['net_profit'] > 0:
            result['status'] = 'profit'
            result['status_message'] = f"Expected profit of ₹{result['net_profit']:,.0f}"
        else:
            result['status'] = 'loss'
            result['status_message'] = f"Expected loss of ₹{abs(result['net_profit']):,.0f}"
        
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True, 'data': result})
        
        crops = list(CROP_COSTS.keys())
        return render_template('predict_profit.html', result=result, crops=crops)
    
    except Exception as e:
        if request.is_json:
            return jsonify({'success': False, 'error': str(e)}), 400
        return render_template('predict_profit.html', 
                               error=f"Error: {str(e)}", 
                               crops=list(CROP_COSTS.keys()))

@prediction_bp.route('/api/profit-prediction', methods=['POST'])
def api_profit_prediction():
    """API endpoint for profit prediction"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    crop_name = data.get('crop_name', '').lower()
    land_size = float(data.get('land_size', 1))
    
    yield_per_acre = CROP_YIELD.get(crop_name, 1500)
    price_per_kg = CROP_PRICES.get(crop_name, 20)
    cost_per_acre = CROP_COSTS.get(crop_name, 15000)
    
    result = calculate_profit_estimate(crop_name, land_size, yield_per_acre, price_per_kg, cost_per_acre)
    return jsonify({'success': True, 'data': result})
