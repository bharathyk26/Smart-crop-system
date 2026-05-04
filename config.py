import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smart-crop-secret-key-2024')
    
    # MySQL Configuration
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'password')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'smart_crop_db')
    
    # OpenWeatherMap API
    WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY', 'your_api_key_here')
    WEATHER_API_URL = 'https://api.openweathermap.org/data/2.5/weather'
    FORECAST_API_URL = 'https://api.openweathermap.org/data/2.5/forecast'
    
    # Upload folder
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # Model paths
    CROP_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'crop_recommendation_model.pkl')
    PROFIT_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'profit_prediction_model.pkl')
    DISEASE_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'disease_detection_model.h5')
    LABEL_ENCODER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'label_encoder.pkl')
    SCALER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'scaler.pkl')
    CLASS_NAMES_PATH = os.path.join(os.path.dirname(__file__), 'models', 'class_names.pkl')
    
    # Default location (Karnataka, India)
    DEFAULT_LAT = 12.9716
    DEFAULT_LON = 77.5946
    DEFAULT_CITY = 'Bengaluru'
