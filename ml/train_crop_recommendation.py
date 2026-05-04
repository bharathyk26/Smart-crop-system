"""
Train Crop Recommendation Model
Dataset: Kaggle Crop Recommendation Dataset
URL: https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def create_sample_data():
    """Create sample training data when Kaggle dataset not available"""
    np.random.seed(42)
    n = 2200
    
    crops = ['rice', 'wheat', 'maize', 'cotton', 'sugarcane', 'tomato', 
             'potato', 'onion', 'groundnut', 'soybean', 'jowar', 'ragi',
             'sunflower', 'banana', 'mango']
    
    # Crop profiles: [N, P, K, temp, humidity, ph, rainfall]
    profiles = {
        'rice':       [80, 45, 40, 23, 82, 6.5, 202],
        'wheat':      [60, 30, 35, 21, 65, 6.7, 72],
        'maize':      [78, 42, 40, 22, 65, 6.5, 60],
        'cotton':     [115, 45, 43, 28, 70, 7.0, 80],
        'sugarcane':  [95, 58, 57, 27, 83, 6.5, 104],
        'tomato':     [62, 40, 40, 25, 75, 6.0, 98],
        'potato':     [47, 67, 51, 19, 72, 5.9, 68],
        'onion':      [50, 35, 35, 23, 60, 6.5, 70],
        'groundnut':  [25, 50, 50, 28, 65, 6.0, 53],
        'soybean':    [43, 36, 38, 24, 68, 6.4, 87],
        'jowar':      [25, 35, 35, 27, 55, 7.0, 45],
        'ragi':       [23, 30, 30, 24, 68, 5.5, 58],
        'sunflower':  [25, 40, 40, 26, 65, 6.5, 65],
        'banana':     [100, 80, 50, 27, 80, 6.0, 104],
        'mango':      [20, 30, 30, 30, 50, 6.5, 95],
    }
    
    data = []
    per_crop = n // len(crops)
    
    for crop, profile in profiles.items():
        for _ in range(per_crop):
            row = [
                max(0, profile[0] + np.random.normal(0, 15)),  # N
                max(0, profile[1] + np.random.normal(0, 10)),  # P
                max(0, profile[2] + np.random.normal(0, 10)),  # K
                profile[3] + np.random.normal(0, 3),           # temp
                min(100, max(0, profile[4] + np.random.normal(0, 8))),  # humidity
                min(9, max(4, profile[5] + np.random.normal(0, 0.5))), # ph
                max(0, profile[6] + np.random.normal(0, 25)),  # rainfall
                crop
            ]
            data.append(row)
    
    df = pd.DataFrame(data, columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall', 'label'])
    return df

def train_model():
    print("🌾 Training Crop Recommendation Model...")
    
    # Load dataset - try Kaggle CSV first, else generate sample
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'Crop_recommendation.csv')
    
    if os.path.exists(csv_path):
        print(f"✅ Loading dataset from {csv_path}")
        df = pd.read_csv(csv_path)
    else:
        print("⚠️  Dataset not found. Generating sample data...")
        print("   Download from: https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset")
        print("   Save as: data/Crop_recommendation.csv")
        df = create_sample_data()
    
    print(f"📊 Dataset shape: {df.shape}")
    print(f"🌱 Crops: {df['label'].nunique()} varieties")
    print(df['label'].value_counts())
    
    # Prepare features
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
    y = df['label']
    
    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    
    # Train Random Forest
    print("\n🤖 Training Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n✅ Model Accuracy: {accuracy * 100:.2f}%")
    print("\n📋 Classification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))
    
    # Save models
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'models'), exist_ok=True)
    
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'crop_recommendation_model.pkl')
    le_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'label_encoder.pkl')
    scaler_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'scaler.pkl')
    
    joblib.dump(model, model_path)
    joblib.dump(le, le_path)
    joblib.dump(scaler, scaler_path)
    
    print(f"\n💾 Models saved:")
    print(f"   ✅ {model_path}")
    print(f"   ✅ {le_path}")
    print(f"   ✅ {scaler_path}")
    
    # Test prediction
    sample = np.array([[80, 45, 40, 23, 82, 6.5, 200]])
    sample_scaled = scaler.transform(sample)
    pred = model.predict(sample_scaled)
    proba = model.predict_proba(sample_scaled)[0]
    top3_idx = np.argsort(proba)[::-1][:3]
    
    print(f"\n🔍 Test Prediction (N=80, P=45, K=40, Temp=23, Humidity=82, pH=6.5, Rain=200mm):")
    for idx in top3_idx:
        crop_name = le.inverse_transform([idx])[0]
        print(f"   {crop_name}: {proba[idx]*100:.1f}%")
    
    return model, le, scaler

if __name__ == '__main__':
    train_model()
    print("\n🎉 Training complete! You can now run the Flask app.")
