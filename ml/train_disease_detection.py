"""
Train Disease Detection CNN Model using Transfer Learning (MobileNetV2)
Dataset: PlantVillage Dataset from Kaggle
URL: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
"""
import os
import numpy as np
import joblib

def train_disease_model():
    """
    Train CNN for plant disease detection.
    
    STEP 1: Download PlantVillage dataset from Kaggle
    STEP 2: Organize into: data/plant_disease/train/ and data/plant_disease/val/
    STEP 3: Run this script
    """
    try:
        import tensorflow as tf
        from tensorflow.keras.applications import MobileNetV2
        from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
        from tensorflow.keras.models import Model
        from tensorflow.keras.preprocessing.image import ImageDataGenerator
        from tensorflow.keras.optimizers import Adam
        from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
    except ImportError:
        print("❌ TensorFlow not installed. Run: pip install tensorflow")
        return
    
    print("🔬 Training Disease Detection CNN Model...")
    print("="*60)
    
    BASE_DIR = os.path.dirname(os.path.dirname(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data', 'plant_disease')
    TRAIN_DIR = os.path.join(DATA_DIR, 'train')
    VAL_DIR = os.path.join(DATA_DIR, 'val')
    MODEL_DIR = os.path.join(BASE_DIR, 'models')
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # Check if dataset exists
    if not os.path.exists(TRAIN_DIR):
        print("⚠️  PlantVillage dataset not found!")
        print("   1. Go to: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset")
        print("   2. Download and extract to: data/plant_disease/")
        print("   3. Structure should be:")
        print("      data/plant_disease/train/Tomato___Early_blight/image1.jpg")
        print("      data/plant_disease/val/Tomato___Early_blight/image1.jpg")
        print("\n   Creating a demo model instead...")
        _create_demo_model(MODEL_DIR)
        return
    
    IMG_SIZE = (224, 224)
    BATCH_SIZE = 32
    EPOCHS = 20
    
    # Data augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        vertical_flip=False,
        zoom_range=0.2,
        shear_range=0.1,
        fill_mode='nearest'
    )
    
    val_datagen = ImageDataGenerator(rescale=1./255)
    
    # Load data
    print("📁 Loading training data...")
    train_gen = train_datagen.flow_from_directory(
        TRAIN_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode='categorical', shuffle=True
    )
    
    val_gen = val_datagen.flow_from_directory(
        VAL_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode='categorical', shuffle=False
    )
    
    num_classes = train_gen.num_classes
    class_names = list(train_gen.class_indices.keys())
    print(f"✅ Classes found: {num_classes}")
    
    # Save class names
    joblib.dump(class_names, os.path.join(MODEL_DIR, 'class_names.pkl'))
    
    # Build model using MobileNetV2 (Transfer Learning)
    print("🏗️  Building MobileNetV2 model...")
    base_model = MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base layers initially
    base_model.trainable = False
    
    # Add custom head
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(512, activation='relu')(x)
    x = Dropout(0.3)(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.2)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    
    # Compile
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print(f"📊 Model parameters: {model.count_params():,}")
    
    # Callbacks
    model_path = os.path.join(MODEL_DIR, 'disease_detection_model.h5')
    callbacks = [
        EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True),
        ModelCheckpoint(model_path, monitor='val_accuracy', save_best_only=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=1e-7)
    ]
    
    # Phase 1: Train head layers only
    print("\n🚀 Phase 1: Training head layers...")
    history = model.fit(
        train_gen,
        epochs=10,
        validation_data=val_gen,
        callbacks=callbacks
    )
    
    # Phase 2: Fine-tune last 50 layers of base model
    print("\n🔧 Phase 2: Fine-tuning...")
    base_model.trainable = True
    for layer in base_model.layers[:-50]:
        layer.trainable = False
    
    model.compile(
        optimizer=Adam(learning_rate=0.0001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    history2 = model.fit(
        train_gen,
        epochs=EPOCHS,
        validation_data=val_gen,
        callbacks=callbacks
    )
    
    # Final evaluation
    print("\n📊 Final Evaluation:")
    val_loss, val_acc = model.evaluate(val_gen)
    print(f"✅ Validation Accuracy: {val_acc * 100:.2f}%")
    print(f"✅ Model saved: {model_path}")

def _create_demo_model(model_dir):
    """Create a minimal demo model structure"""
    class_names = [
        'Apple___Apple_scab', 'Apple___Black_rot', 'Apple___Cedar_apple_rust',
        'Apple___healthy', 'Corn___Common_rust', 'Corn___Northern_Leaf_Blight',
        'Corn___healthy', 'Potato___Early_blight', 'Potato___Late_blight',
        'Potato___healthy', 'Tomato___Early_blight', 'Tomato___Late_blight',
        'Tomato___Leaf_Mold', 'Tomato___Spider_mites', 'Tomato___healthy'
    ]
    
    class_names_path = os.path.join(model_dir, 'class_names.pkl')
    joblib.dump(class_names, class_names_path)
    print(f"✅ Demo class names saved: {class_names_path}")
    print("   Note: Download PlantVillage dataset and retrain for real predictions.")

if __name__ == '__main__':
    train_disease_model()
