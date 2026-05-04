"""English to Kannada Translation Module"""

# Static dictionary for common agricultural terms
KANNADA_DICT = {
    # Crops
    'rice': 'ಭತ್ತ', 'wheat': 'ಗೋಧಿ', 'maize': 'ಜೋಳ', 'corn': 'ಮೆಕ್ಕೆ ಜೋಳ',
    'cotton': 'ಹತ್ತಿ', 'sugarcane': 'ಕಬ್ಬು', 'tomato': 'ಟೊಮ್ಯಾಟೊ',
    'potato': 'ಆಲೂಗಡ್ಡೆ', 'onion': 'ಈರುಳ್ಳಿ', 'groundnut': 'ಶೇಂಗಾ',
    'soybean': 'ಸೋಯಾಬೀನ್', 'sunflower': 'ಸೂರ್ಯಕಾಂತಿ', 'jowar': 'ಜೋಳ',
    'ragi': 'ರಾಗಿ', 'banana': 'ಬಾಳೆ', 'mango': 'ಮಾವು',
    'grapes': 'ದ್ರಾಕ್ಷಿ', 'pomegranate': 'ದಾಳಿಂಬೆ', 'coconut': 'ತೆಂಗಿನಕಾಯಿ',
    'arecanut': 'ಅಡಿಕೆ', 'coffee': 'ಕಾಫಿ', 'pepper': 'ಮೆಣಸು',
    'cardamom': 'ಏಲಕ್ಕಿ', 'turmeric': 'ಅರಿಶಿನ', 'ginger': 'ಶುಂಠಿ',

    # Soil types
    'sandy': 'ಮರಳು ಮಣ್ಣು', 'loamy': 'ಗೋಡು ಮಣ್ಣು', 'clay': 'ಜೇಡಿ ಮಣ್ಣು',
    'black soil': 'ಕಪ್ಪು ಮಣ್ಣು', 'red soil': 'ಕೆಂಪು ಮಣ್ಣು',
    'alluvial': 'ಮೆಕ್ಕಲು ಮಣ್ಣು', 'laterite': 'ಲ್ಯಾಟರೈಟ್ ಮಣ್ಣು',

    # Weather
    'rainfall': 'ಮಳೆ', 'temperature': 'ತಾಪಮಾನ', 'humidity': 'ಆರ್ದ್ರತೆ',
    'sunny': 'ಬಿಸಿಲು', 'cloudy': 'ಮೋಡ', 'rainy': 'ಮಳೆ', 'windy': 'ಗಾಳಿ',
    'drought': 'ಬರ', 'flood': 'ಪ್ರವಾಹ',

    # Farming terms
    'farmer': 'ರೈತ', 'farm': 'ಜಮೀನು', 'field': 'ಹೊಲ', 'crop': 'ಬೆಳೆ',
    'harvest': 'ಕೊಯ್ಲು', 'sow': 'ಬಿತ್ತನೆ', 'irrigation': 'ನೀರಾವರಿ',
    'fertilizer': 'ಗೊಬ್ಬರ', 'pesticide': 'ಕ್ರಿಮಿನಾಶಕ', 'seed': 'ಬೀಜ',
    'profit': 'ಲಾಭ', 'loss': 'ನಷ್ಟ', 'yield': 'ಇಳುವರಿ', 'price': 'ಬೆಲೆ',
    'acre': 'ಎಕರೆ', 'hectare': 'ಹೆಕ್ಟೇರ್', 'market': 'ಮಾರುಕಟ್ಟೆ',
    'disease': 'ರೋಗ', 'healthy': 'ಆರೋಗ್ಯಕರ', 'treatment': 'ಚಿಕಿತ್ಸೆ',

    # Seasons
    'kharif': 'ಖರೀಫ್', 'rabi': 'ರಬಿ', 'zaid': 'ಜಾಯದ್', 'summer': 'ಬೇಸಿಗೆ',
    'winter': 'ಚಳಿಗಾಲ', 'monsoon': 'ಮಾನ್ಸೂನ್',

    # Common words
    'good': 'ಒಳ್ಳೆಯ', 'bad': 'ಕೆಟ್ಟ', 'best': 'ಅತ್ಯುತ್ತಮ', 'worst': 'ಅತ್ಯಂತ ಕೆಟ್ಟ',
    'high': 'ಹೆಚ್ಚು', 'low': 'ಕಡಿಮೆ', 'medium': 'ಮಧ್ಯಮ',
    'water': 'ನೀರು', 'soil': 'ಮಣ್ಣು', 'land': 'ಭೂಮಿ',
    'nitrogen': 'ಸಾರಜನಕ', 'phosphorus': 'ರಂಜಕ', 'potassium': 'ಪೊಟ್ಯಾಶ್',
    'recommendation': 'ಶಿಫಾರಸು', 'prediction': 'ಮುನ್ಸೂಚನೆ',
    'kg': 'ಕಿ.ಗ್ರಾ', 'rupees': 'ರೂಪಾಯಿ',
}

def translate_to_kannada(text):
    """
    Translate English text to Kannada.
    Uses Google Translate API with fallback to dictionary.
    """
    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.translate(text, dest='kn', src='en')
        return result.text
    except Exception:
        # Fallback: word-by-word dictionary lookup
        return _dict_translate(text)

def _dict_translate(text):
    """Dictionary-based translation fallback"""
    words = text.lower().split()
    translated = []
    for word in words:
        clean_word = word.strip('.,!?')
        if clean_word in KANNADA_DICT:
            translated.append(KANNADA_DICT[clean_word])
        else:
            translated.append(word)  # Keep original if not found
    return ' '.join(translated)

def get_kannada_word(english_word):
    """Get Kannada translation for a single word"""
    return KANNADA_DICT.get(english_word.lower(), english_word)

def translate_crop_name(crop_name):
    """Get Kannada name for a crop"""
    return KANNADA_DICT.get(crop_name.lower(), crop_name)
