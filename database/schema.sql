-- Smart Crop Profit Prediction System - Database Schema
-- Run this file in MySQL to set up the database

CREATE DATABASE IF NOT EXISTS smart_crop_db;
USE smart_crop_db;

-- Farmers table
CREATE TABLE IF NOT EXISTS farmers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) UNIQUE NOT NULL,
    email VARCHAR(100),
    village VARCHAR(100),
    district VARCHAR(100),
    state VARCHAR(100) DEFAULT 'Karnataka',
    total_land_acres DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Land details table
CREATE TABLE IF NOT EXISTS land_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    land_name VARCHAR(100),
    area_acres DECIMAL(10,2) NOT NULL,
    soil_type ENUM('Sandy','Loamy','Clay','Silt','Peaty','Chalky','Black','Red','Alluvial') NOT NULL,
    irrigation_type ENUM('Rainfed','Canal','Borewell','Drip','Sprinkler') DEFAULT 'Rainfed',
    ph_level DECIMAL(4,2),
    nitrogen DECIMAL(8,2),
    phosphorus DECIMAL(8,2),
    potassium DECIMAL(8,2),
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE
);

-- Crop history table
CREATE TABLE IF NOT EXISTS crop_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    land_id INT,
    crop_name VARCHAR(100) NOT NULL,
    season ENUM('Kharif','Rabi','Zaid','Annual') NOT NULL,
    sowing_date DATE,
    harvest_date DATE,
    area_acres DECIMAL(10,2),
    yield_kg DECIMAL(10,2),
    selling_price_per_kg DECIMAL(10,2),
    total_revenue DECIMAL(12,2),
    total_cost DECIMAL(12,2),
    net_profit DECIMAL(12,2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE,
    FOREIGN KEY (land_id) REFERENCES land_details(id) ON DELETE SET NULL
);

-- Predictions log table
CREATE TABLE IF NOT EXISTS prediction_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT,
    prediction_type ENUM('profit','recommendation','disease') NOT NULL,
    input_data JSON,
    result JSON,
    confidence DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE SET NULL
);

-- Disease detections table
CREATE TABLE IF NOT EXISTS disease_detections (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT,
    crop_name VARCHAR(100),
    image_path VARCHAR(255),
    disease_detected VARCHAR(200),
    confidence DECIMAL(5,2),
    treatment_advice TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE SET NULL
);

-- Crop info table (reference data)
CREATE TABLE IF NOT EXISTS crop_info (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) UNIQUE NOT NULL,
    crop_name_kannada VARCHAR(200),
    season ENUM('Kharif','Rabi','Zaid','Annual') NOT NULL,
    sowing_months VARCHAR(100),
    harvest_months VARCHAR(100),
    days_to_harvest INT,
    ideal_soil VARCHAR(200),
    ideal_rainfall_mm VARCHAR(50),
    ideal_temp_celsius VARCHAR(50),
    avg_yield_kg_per_acre DECIMAL(10,2),
    avg_price_per_kg DECIMAL(10,2),
    description TEXT
);

-- Insert reference crop data
INSERT IGNORE INTO crop_info 
(crop_name, crop_name_kannada, season, sowing_months, harvest_months, days_to_harvest, ideal_soil, ideal_rainfall_mm, ideal_temp_celsius, avg_yield_kg_per_acre, avg_price_per_kg, description) VALUES
('Rice', 'ಭತ್ತ', 'Kharif', 'June-July', 'November-December', 150, 'Clay, Loamy', '1000-2000', '20-35', 1800, 20, 'Major staple crop of Karnataka'),
('Wheat', 'ಗೋಧಿ', 'Rabi', 'November-December', 'March-April', 120, 'Loamy, Clay', '450-650', '15-25', 1500, 22, 'Important winter crop'),
('Maize', 'ಜೋಳ', 'Kharif', 'June-July', 'September-October', 90, 'Sandy Loam', '500-800', '21-27', 2000, 15, 'Versatile crop used for food and feed'),
('Cotton', 'ಹತ್ತಿ', 'Kharif', 'May-June', 'November-January', 180, 'Black, Clay', '600-1200', '21-30', 800, 55, 'Important cash crop'),
('Sugarcane', 'ಕಬ್ಬು', 'Annual', 'January-March', 'December-March', 365, 'Loamy, Clay', '1500-2500', '20-35', 35000, 3, 'Major cash crop in Karnataka'),
('Tomato', 'ಟೊಮ್ಯಾಟೊ', 'Rabi', 'October-November', 'January-March', 90, 'Sandy Loam', '600-1200', '20-27', 8000, 12, 'High-value vegetable crop'),
('Potato', 'ಆಲೂಗಡ್ಡೆ', 'Rabi', 'October-November', 'January-February', 90, 'Sandy Loam', '500-750', '15-20', 6000, 10, 'Popular vegetable crop'),
('Onion', 'ಈರುಳ್ಳಿ', 'Rabi', 'October-December', 'February-April', 120, 'Loamy', '650-750', '13-24', 5000, 15, 'Important vegetable crop'),
('Groundnut', 'ಶೇಂಗಾ', 'Kharif', 'June-July', 'October-November', 120, 'Sandy Loam', '500-1200', '25-30', 1200, 45, 'Important oilseed crop'),
('Soybean', 'ಸೋಯಾಬೀನ್', 'Kharif', 'June-July', 'October-November', 100, 'Loamy', '600-850', '20-30', 1000, 40, 'Protein-rich oilseed crop'),
('Sunflower', 'ಸೂರ್ಯಕಾಂತಿ', 'Rabi', 'October-November', 'February-March', 100, 'Loamy', '500-750', '20-25', 800, 48, 'Important oilseed crop'),
('Jowar', 'ಜೋಳ', 'Kharif', 'June-July', 'October-November', 110, 'Black, Loamy', '400-1000', '26-32', 1000, 18, 'Drought-resistant cereal crop'),
('Ragi', 'ರಾಗಿ', 'Kharif', 'June-July', 'October-November', 120, 'Red, Sandy', '300-1000', '11-27', 1200, 22, 'Nutritious millet crop, staple in Karnataka'),
('Banana', 'ಬಾಳೆ', 'Annual', 'January-February', 'Year-round', 300, 'Loamy, Clay', '1200-2200', '15-35', 20000, 8, 'Important fruit crop'),
('Mango', 'ಮಾವು', 'Annual', 'June-July', 'April-June', 1825, 'Loamy', '750-2500', '24-27', 5000, 30, 'King of fruits');

-- Weather logs table
CREATE TABLE IF NOT EXISTS weather_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(100),
    temperature DECIMAL(5,2),
    humidity INT,
    rainfall DECIMAL(8,2),
    weather_condition VARCHAR(100),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_farmer_phone ON farmers(phone);
CREATE INDEX idx_crop_history_farmer ON crop_history(farmer_id);
CREATE INDEX idx_predictions_farmer ON prediction_logs(farmer_id);
CREATE INDEX idx_crop_info_name ON crop_info(crop_name);

SELECT 'Database setup complete!' AS Status;
