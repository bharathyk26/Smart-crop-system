"""Translation Routes"""
from flask import Blueprint, render_template, request, jsonify
from utils.translation import translate_to_kannada, KANNADA_DICT

translation_bp = Blueprint('translation', __name__)

@translation_bp.route('/translate', methods=['GET', 'POST'])
def translate():
    translated = None
    original = None
    error = None
    
    if request.method == 'POST':
        original = request.form.get('text', '')
        if original:
            try:
                translated = translate_to_kannada(original)
            except Exception as e:
                error = str(e)
    
    return render_template('translate.html', 
                           translated=translated, 
                           original=original,
                           error=error,
                           dictionary=KANNADA_DICT)

@translation_bp.route('/api/translate', methods=['POST'])
def api_translate():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        result = translate_to_kannada(data['text'])
        return jsonify({'success': True, 'original': data['text'], 'translated': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@translation_bp.route('/api/translate-word/<word>')
def translate_word(word):
    from utils.translation import get_kannada_word
    result = get_kannada_word(word)
    return jsonify({'word': word, 'kannada': result})
