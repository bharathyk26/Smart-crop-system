"""
Train Crop Profit/Yield Prediction Model
Dataset: Kaggle Crop Yield Prediction Dataset
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error
import joblib
import os

CROP_YIELDS = {
    'rice': 1800, 'wheat': 1500, 'maize': 2000, 'cotton': 800,
    'sugarcane': 35000, 'tomato': 8000, 'potato': 6000, 'onion': 5000,
    'groundnut': 1200, 'soybean': 1000, 'jowar': 1000, 'ragi': 1200,
    'sunflower': 800, 'banana': 20000, 'mango': 5000
}

SOIL_ENCODING = {
    'Sandy': 0, 'Loamy': 1, 'Clay': 2, 'Silt': 3,
    'Black': 4, 'Red': 5, 'Alluvial': 6
}

def generate_training_data(n=5000):
    """Generate synthetic training data for yield prediction"""
    np.random.seed(42)
    data = []
    crops = list(CROP_YIELDS.keys())
    soils = list(SOIL_ENCODING.values())
    
    for _ in range(n):
        crop = np.random.choice(crops)
        base_yield = CROP_YIELDS[crop]
        soil = np.random.choice(soils)
        area = np.random.uniform(0.5, 50)
        rainfall = np.random.uniform(200, 2500)
        N = np.random.uniform(10, 150)
        P = np.random.uniform(5, 80)
        K = np.random.uniform(5, 80)
        temp = np.random.uniform(15, 40)
        humidity = np.random.uniform(30, 95)
        
        # Yield influenced by conditions
        rain_factor = min(max(rainfall / 800, 0.6), 1.4)
        nutrient_factor = min((N + P + K) / 250, 1.3)
        temp_factor = 1.0 - abs(temp - 25) * 0.01
        soil_factor = 0.9 + (soil / 10)
        
        actual_yield = base_yield * area * rain_factor * nutrient_factor * temp_factor * soil_factor
        actual_yield += np.random.normal(0, base_yield * area * 0.1)
        actual_yield = max(0, actual_yield)
        
        data.append([N, P, K, rainfall, soil, area, temp, humidity, actual_yield])
    
    return pd.DataFrame(data, columns=['N', 'P', 'K', 'rainfall', 'soil_type', 
                                        'area_acres', 'temperature', 'humidity', 'yield_kg'])

def train_model():
    print("📈 Training Profit/Yield Prediction Model...")
    
    # Try to load real dataset
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'crop_yield.csv')
    
    if os.path.exists(csv_path):
        print(f"✅ Loading dataset: {csv_path}")
        df = pd.read_csv(csv_path)
        # Adjust column names as needed
        feature_cols = ['N', 'P', 'K', 'rainfall', 'soil_type', 'area_acres', 'temperature', 'humidity']
        target_col = 'yield_kg'
        available = [c for c in feature_cols if c in df.columns]
        X = df[available]
        y = df[target_col]
    else:
        print("⚠️  Dataset not found. Using synthetic data.")
        df = generate_training_data(5000)
        X = df[['N', 'P', 'K', 'rainfall', 'soil_type', 'area_acres', 'temperature', 'humidity']]
        y = df['yield_kg']
    
    print(f"📊 Samples: {len(df)}")
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    
    # Train Gradient Boosting Regressor
    print("🤖 Training Gradient Boosting Regressor...")
    model = GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.1,
        max_depth=6,
        random_state=42
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"\n✅ R² Score: {r2:.4f}")
    print(f"✅ Mean Absolute Error: {mae:.2f} kg")
    
    # Save
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'models'), exist_ok=True)
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'profit_prediction_model.pkl')
    scaler_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'profit_scaler.pkl')
    
    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)
    
    print(f"\n💾 Saved: {model_path}")
    print(f"💾 Saved: {scaler_path}")
    
    return model, scaler

if __name__ == '__main__':
    train_model()
    print("\n🎉 Profit prediction model trained!")
