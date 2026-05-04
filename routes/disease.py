"""Disease Detection Routes"""
from flask import Blueprint, render_template, request, jsonify, current_app
import os
import numpy as np
from utils.helpers import save_uploaded_file, DISEASE_TREATMENTS

disease_bp = Blueprint('disease', __name__)

SUPPORTED_CROPS = [
    'Apple', 'Blueberry', 'Cherry', 'Corn', 'Grape', 'Orange',
    'Peach', 'Pepper', 'Potato', 'Raspberry', 'Soybean', 
    'Strawberry', 'Tomato', 'Squash'
]

@disease_bp.route('/disease-detection', methods=['GET', 'POST'])
def disease_detection():
    if request.method == 'GET':
        return render_template('disease_detection.html', crops=SUPPORTED_CROPS)
    
    if 'image' not in request.files:
        return render_template('disease_detection.html', 
                               error='No image uploaded', crops=SUPPORTED_CROPS)
    
    file = request.files['image']
    farmer_id = request.form.get('farmer_id')
    crop_name = request.form.get('crop_name', 'Unknown')
    
    if file.filename == '':
        return render_template('disease_detection.html', 
                               error='No file selected', crops=SUPPORTED_CROPS)
    
    filepath, filename = save_uploaded_file(file)
    
    if not filepath:
        return render_template('disease_detection.html', 
                               error='Invalid file type. Use JPG, PNG, or JPEG', 
                               crops=SUPPORTED_CROPS)
    
    try:
        result = _predict_disease(filepath)
        
        # Get treatment info
        disease_key = result['disease']
        treatment_info = DISEASE_TREATMENTS.get(disease_key, {
            'kannada': 'ಅಜ್ಞಾತ ರೋಗ',
            'treatment': 'Consult an agricultural expert for diagnosis and treatment.',
            'prevention': 'Regular monitoring and good agricultural practices are recommended.'
        })
        
        result['treatment'] = treatment_info['treatment']
        result['prevention'] = treatment_info['prevention']
        result['disease_kannada'] = treatment_info['kannada']
        result['image_filename'] = filename
        result['crop_analyzed'] = crop_name
        
        # Save to database if farmer_id provided
        if farmer_id:
            try:
                from database.db import execute_query
                execute_query(
                    """INSERT INTO disease_detections 
                       (farmer_id, crop_name, image_path, disease_detected, confidence, treatment_advice)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (farmer_id, crop_name, filename, result['disease'], 
                     result['confidence'], result['treatment']),
                    commit=True
                )
            except Exception as db_err:
                print(f"DB save error: {db_err}")
        
        return render_template('disease_detection.html', 
                               result=result, crops=SUPPORTED_CROPS)
    
    except Exception as e:
        return render_template('disease_detection.html', 
                               error=f"Prediction error: {str(e)}", 
                               crops=SUPPORTED_CROPS)

def _predict_disease(image_path):
    """Predict disease from image"""
    model_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'models', 'disease_detection_model.h5'
    )
    class_names_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'models', 'class_names.pkl'
    )
    
    if os.path.exists(model_path) and os.path.exists(class_names_path):
        try:
            import tensorflow as tf
            import joblib
            from PIL import Image
            
            model = tf.keras.models.load_model(model_path)
            class_names = joblib.load(class_names_path)
            
            # Preprocess image
            img = Image.open(image_path).convert('RGB')
            img = img.resize((224, 224))
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            
            predictions = model.predict(img_array)
            predicted_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_idx]) * 100
            disease_name = class_names[predicted_idx]
            
            return {
                'disease': disease_name,
                'confidence': round(confidence, 2),
                'is_healthy': 'healthy' in disease_name.lower()
            }
        except Exception as e:
            print(f"Model prediction error: {e}")
    
    # Demo prediction when model not available
    return _demo_prediction(image_path)

def _demo_prediction(image_path):
    """Demo prediction when model not trained yet"""
    import random
    diseases = [
        ('Tomato___Early_blight', 87.3, False),
        ('Potato___Late_blight', 91.5, False),
        ('Healthy', 95.2, True),
        ('Corn___Common_rust', 82.1, False),
    ]
    disease, conf, healthy = random.choice(diseases)
    return {
        'disease': disease,
        'confidence': conf,
        'is_healthy': healthy,
        'demo': True
    }

@disease_bp.route('/api/disease-detect', methods=['POST'])
def api_disease_detect():
    """JSON API endpoint for disease detection"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    filepath, filename = save_uploaded_file(file)
    
    if not filepath:
        return jsonify({'error': 'Invalid file'}), 400
    
    result = _predict_disease(filepath)
    return jsonify({'success': True, 'data': result})
