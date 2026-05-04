import os
import joblib
import numpy as np
from werkzeug.utils import secure_filename
from flask import current_app

# Crop harvesting info
CROP_HARVEST_INFO = {
    'rice': {'days': 150, 'season': 'Kharif', 'sow': 'June-July', 'harvest': 'Nov-Dec'},
    'wheat': {'days': 120, 'season': 'Rabi', 'sow': 'Nov-Dec', 'harvest': 'Mar-Apr'},
    'maize': {'days': 90, 'season': 'Kharif', 'sow': 'Jun-Jul', 'harvest': 'Sep-Oct'},
    'cotton': {'days': 180, 'season': 'Kharif', 'sow': 'May-Jun', 'harvest': 'Nov-Jan'},
    'sugarcane': {'days': 365, 'season': 'Annual', 'sow': 'Jan-Mar', 'harvest': 'Dec-Mar'},
    'tomato': {'days': 90, 'season': 'Rabi', 'sow': 'Oct-Nov', 'harvest': 'Jan-Mar'},
    'potato': {'days': 90, 'season': 'Rabi', 'sow': 'Oct-Nov', 'harvest': 'Jan-Feb'},
    'onion': {'days': 120, 'season': 'Rabi', 'sow': 'Oct-Dec', 'harvest': 'Feb-Apr'},
    'groundnut': {'days': 120, 'season': 'Kharif', 'sow': 'Jun-Jul', 'harvest': 'Oct-Nov'},
    'soybean': {'days': 100, 'season': 'Kharif', 'sow': 'Jun-Jul', 'harvest': 'Oct-Nov'},
    'jowar': {'days': 110, 'season': 'Kharif', 'sow': 'Jun-Jul', 'harvest': 'Oct-Nov'},
    'ragi': {'days': 120, 'season': 'Kharif', 'sow': 'Jun-Jul', 'harvest': 'Oct-Nov'},
    'banana': {'days': 300, 'season': 'Annual', 'sow': 'Jan-Feb', 'harvest': 'Year-round'},
    'mango': {'days': 1825, 'season': 'Annual', 'sow': 'Jun-Jul', 'harvest': 'Apr-Jun'},
    'sunflower': {'days': 100, 'season': 'Rabi', 'sow': 'Oct-Nov', 'harvest': 'Feb-Mar'},
}

# Disease treatment info
DISEASE_TREATMENTS = {
    'Apple___Apple_scab': {
        'kannada': 'ಸೇಬು ತ್ವಚೆ ರೋಗ',
        'treatment': 'Apply fungicide (Mancozeb/Captan). Remove infected leaves. Ensure good air circulation.',
        'prevention': 'Use resistant varieties. Apply preventive fungicide sprays.'
    },
    'Apple___Black_rot': {
        'kannada': 'ಸೇಬು ಕಪ್ಪು ಕೊಳೆ',
        'treatment': 'Remove infected fruits and cankers. Apply copper-based fungicide.',
        'prevention': 'Prune dead wood. Maintain orchard hygiene.'
    },
    'Tomato___Early_blight': {
        'kannada': 'ಟೊಮ್ಯಾಟೊ ಆರಂಭಿಕ ಎಲೆ ರೋಗ',
        'treatment': 'Apply Mancozeb or Chlorothalonil fungicide every 7-10 days.',
        'prevention': 'Crop rotation. Avoid overhead irrigation. Use mulch.'
    },
    'Tomato___Late_blight': {
        'kannada': 'ಟೊಮ್ಯಾಟೊ ತಡ ಎಲೆ ರೋಗ',
        'treatment': 'Apply Metalaxyl + Mancozeb. Remove infected plants immediately.',
        'prevention': 'Use resistant varieties. Improve drainage. Avoid excessive moisture.'
    },
    'Corn___Common_rust': {
        'kannada': 'ಜೋಳ ತುಕ್ಕು ರೋಗ',
        'treatment': 'Apply propiconazole or azoxystrobin fungicide.',
        'prevention': 'Plant resistant hybrids. Early planting.'
    },
    'Potato___Early_blight': {
        'kannada': 'ಆಲೂ ಆರಂಭಿಕ ರೋಗ',
        'treatment': 'Apply Mancozeb. Remove lower infected leaves.',
        'prevention': 'Proper spacing. Avoid water stress. Crop rotation.'
    },
    'Potato___Late_blight': {
        'kannada': 'ಆಲೂ ತಡ ರೋಗ',
        'treatment': 'Apply Metalaxyl fungicide. Destroy infected plants.',
        'prevention': 'Use certified disease-free seed. Improve drainage.'
    },
    'Healthy': {
        'kannada': 'ಆರೋಗ್ಯಕರ',
        'treatment': 'No treatment needed. Your crop is healthy!',
        'prevention': 'Continue regular monitoring and good agricultural practices.'
    }
}

def allowed_file(filename):
    """Check if file extension is allowed"""
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'png','jpg','jpeg','gif'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed

def save_uploaded_file(file):
    """Save uploaded file and return the path"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        return filepath, filename
    return None, None

def load_model(model_path):
    """Load a joblib model"""
    try:
        if os.path.exists(model_path):
            return joblib.load(model_path)
        return None
    except Exception as e:
        print(f"Error loading model {model_path}: {e}")
        return None

def get_crop_harvest_info(crop_name):
    """Get harvesting information for a crop"""
    crop_lower = crop_name.lower().strip()
    return CROP_HARVEST_INFO.get(crop_lower, {
        'days': 120,
        'season': 'Kharif',
        'sow': 'June-July',
        'harvest': 'October-November'
    })

def calculate_profit_estimate(crop, area_acres, yield_kg_per_acre, price_per_kg, cost_per_acre):
    """Calculate estimated profit"""
    total_yield = area_acres * yield_kg_per_acre
    total_revenue = total_yield * price_per_kg
    total_cost = area_acres * cost_per_acre
    net_profit = total_revenue - total_cost
    profit_per_acre = net_profit / area_acres if area_acres > 0 else 0
    roi = (net_profit / total_cost * 100) if total_cost > 0 else 0
    
    return {
        'total_yield_kg': round(total_yield, 2),
        'total_revenue': round(total_revenue, 2),
        'total_cost': round(total_cost, 2),
        'net_profit': round(net_profit, 2),
        'profit_per_acre': round(profit_per_acre, 2),
        'roi_percent': round(roi, 2)
    }

def get_soil_encoding():
    """Return soil type encoding"""
    return {
        'Sandy': 0, 'Loamy': 1, 'Clay': 2, 'Silt': 3,
        'Peaty': 4, 'Chalky': 5, 'Black': 6, 'Red': 7, 'Alluvial': 8
    }

def format_currency(amount):
    """Format amount in Indian Rupees"""
    if amount >= 100000:
        return f"₹{amount/100000:.2f} Lakhs"
    elif amount >= 1000:
        return f"₹{amount:,.0f}"
    else:
        return f"₹{amount:.2f}"
