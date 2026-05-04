"""
Smart Crop Profit Prediction & Advisory System
Main Flask Application
"""
import os
from flask import Flask, render_template, jsonify
from flask_cors import CORS
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS
    CORS(app)
    
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), 'models'), exist_ok=True)
    
    # Initialize database
    try:
        from database.db import init_db
        init_db(app)
    except Exception as e:
        print(f"⚠️  Database not connected: {e}")
        print("   Run: mysql -u root -p < database/schema.sql")
    
    # Register blueprints
    from routes.prediction import prediction_bp
    from routes.recommendation import recommendation_bp
    from routes.weather import weather_bp
    from routes.disease import disease_bp
    from routes.farmer import farmer_bp
    from routes.translation import translation_bp
    
    app.register_blueprint(prediction_bp)
    app.register_blueprint(recommendation_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(disease_bp)
    app.register_blueprint(farmer_bp)
    app.register_blueprint(translation_bp)
    
    # Main routes
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/health')
    def health():
        return jsonify({'status': 'ok', 'message': 'Smart Crop System Running!'})
    
    @app.errorhandler(404)
    def not_found(e):
        return render_template('index.html', error='Page not found'), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("🌾 Smart Crop Profit Prediction & Advisory System")
    print("=" * 60)
    print("📍 Running on: http://127.0.0.1:5000")
    print("🛑 Press Ctrl+C to stop")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
