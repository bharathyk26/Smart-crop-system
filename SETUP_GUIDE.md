# 🌾 Smart Crop Profit Prediction & Advisory System
## Complete Setup Guide — ಸಂಪೂರ್ಣ ಸ್ಥಾಪನೆ ಮಾರ್ಗದರ್ಶಿ

---

## 📁 Project Structure
```
smart_crop_system/
├── app.py                          ← Main Flask app (run this)
├── config.py                       ← Configuration
├── requirements.txt                ← Python packages
├── .env                            ← Your API keys (edit this)
├── database/
│   ├── schema.sql                  ← MySQL database setup
│   └── db.py                       ← DB helper
├── routes/
│   ├── prediction.py               ← Profit prediction
│   ├── recommendation.py           ← Crop recommendation
│   ├── weather.py                  ← Weather API
│   ├── disease.py                  ← Disease detection
│   ├── farmer.py                   ← Farmer management
│   └── translation.py             ← Kannada translation
├── ml/
│   ├── train_crop_recommendation.py ← Train ML model
│   ├── train_profit_prediction.py   ← Train profit model
│   └── train_disease_detection.py   ← Train CNN model
├── models/                         ← Trained models go here (auto-created)
├── templates/                      ← HTML pages
│   ├── base.html
│   ├── index.html
│   ├── predict_profit.html
│   ├── recommend_crop.html
│   ├── weather.html
│   ├── disease_detection.html
│   ├── farmer_profile.html
│   └── translate.html
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── uploads/                    ← Uploaded disease images
└── utils/
    ├── helpers.py
    └── translation.py
```

---

## ⚙️ STEP 1 — Install Python

Download Python 3.10 or 3.11 from https://python.org
✅ Check "Add to PATH" during installation

Verify:
```bash
python --version
pip --version
```

---

## 🗄️ STEP 2 — Install MySQL

### Windows:
1. Download MySQL Community Server: https://dev.mysql.com/downloads/mysql/
2. Install with default settings
3. Set root password (remember it!)
4. Open MySQL Workbench or MySQL Shell

### Ubuntu/Linux:
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

### Create Database:
```bash
# Open MySQL
mysql -u root -p

# Run schema file
source /path/to/smart_crop_system/database/schema.sql;

# OR copy-paste the contents of schema.sql in MySQL console
```

---

## 📦 STEP 3 — Install Python Packages

Open terminal/command prompt in the project folder:

```bash
cd smart_crop_system

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install all packages
pip install -r requirements.txt
```

### If you have issues with mysqlclient on Windows:
```bash
pip install PyMySQL
```
Then change in database/db.py:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

---

## 🔑 STEP 4 — Configure .env File

Edit the `.env` file with your settings:

```
SECRET_KEY=any-random-secret-key-here
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password_here
MYSQL_DB=smart_crop_db
WEATHER_API_KEY=your_openweathermap_api_key
```

### Get Free OpenWeatherMap API Key:
1. Go to: https://openweathermap.org/api
2. Click "Sign Up" (free)
3. Go to API keys section
4. Copy your API key
5. Paste in .env file

---

## 🤖 STEP 5 — Train ML Models

### Option A: Quick start (uses sample data — no download needed)
```bash
cd smart_crop_system
python ml/train_crop_recommendation.py
python ml/train_profit_prediction.py
```

### Option B: Real Kaggle Datasets (BETTER accuracy)

#### Download these datasets:

**1. Crop Recommendation Dataset**
- URL: https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset
- Download: Crop_recommendation.csv
- Save to: `data/Crop_recommendation.csv`

**2. Crop Yield Dataset**
- URL: https://www.kaggle.com/datasets/patelris/crop-yield-prediction-dataset
- Download CSV file
- Save to: `data/crop_yield.csv`

**3. PlantVillage Disease Dataset (for CNN)**
- URL: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
- Download and extract
- Organize into `data/plant_disease/train/` and `data/plant_disease/val/`
  ```
  data/
  └── plant_disease/
      ├── train/
      │   ├── Tomato___Early_blight/
      │   │   ├── img1.jpg
      │   │   └── img2.jpg
      │   └── Potato___Late_blight/
      │       └── img1.jpg
      └── val/
          ├── Tomato___Early_blight/
          └── ...
  ```

#### Then run:
```bash
mkdir data
python ml/train_crop_recommendation.py
python ml/train_profit_prediction.py
python ml/train_disease_detection.py  # Requires TensorFlow + PlantVillage data
```

---

## 🚀 STEP 6 — Run the Application

```bash
# Make sure virtual environment is active
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# Run Flask app
python app.py
```

Open your browser: **http://127.0.0.1:5000**

---

## 🌐 Features & Pages

| Page | URL | Feature |
|------|-----|---------|
| Home | / | Dashboard & overview |
| Profit Predict | /predict-profit | ML-based profit estimation |
| Crop Recommend | /recommend-crop | Best crop for your soil |
| Weather | /weather | Live weather + advice |
| Disease Detect | /disease-detection | CNN-based disease ID |
| Farmers | /farmers | Farmer management |
| Translation | /translate | English → Kannada |

---

## 🧪 Test Without Database (Demo Mode)

If MySQL is not set up, the app still works in limited mode:
- Profit prediction ✅
- Crop recommendation ✅
- Weather (demo data) ✅
- Disease detection (demo prediction) ✅
- Farmer management ❌ (needs MySQL)

---

## 🐛 Common Issues & Fixes

### Issue: "ModuleNotFoundError: No module named 'flask'"
```bash
pip install flask
# Or activate virtual environment first
```

### Issue: "MySQLdb._exceptions.OperationalError"
- Check MySQL is running
- Verify credentials in .env file
- Run schema.sql to create database

### Issue: TensorFlow installation fails
```bash
pip install tensorflow-cpu  # Lighter version without GPU
```

### Issue: "Port 5000 already in use"
```bash
python app.py  # Change port in app.py to 5001
# OR
python -c "from app import app; app.run(port=5001)"
```

### Issue: Google Translate not working
- The app has a built-in dictionary as fallback
- Install: `pip install googletrans==4.0.0rc1`

---

## 📱 Making it Production-Ready

For deployment on a server:

```bash
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

For Nginx + SSL setup, use a cloud server (AWS, DigitalOcean, etc.)

---

## 📊 Data Sources Summary

| Data | Source | Link |
|------|--------|-------|
| Crop Recommendation | Kaggle | kaggle.com |
| Crop Yield India | data.gov.in | data.gov.in |
| Plant Disease Images | PlantVillage | kaggle.com |
| Live Weather | OpenWeatherMap | openweathermap.org |
| Karnataka Crop Data | Raitamitra | raitamitra.kar.nic.in |
| Soil Health | Soil Health Portal | soilhealth.dac.gov.in |

---

## 📞 Help Resources

- Kisan Call Centre: **1800-180-1551** (Free)
- Karnataka Agriculture: **1800-425-1553**
- ICAR: icar.org.in
- KVK Locator: kvk.icar.gov.in

---

**Built with ❤️ for Karnataka Farmers | ಕರ್ನಾಟಕ ರೈತರಿಗಾಗಿ ❤️ ನಿರ್ಮಿಸಲಾಗಿದೆ**
