"""Weather API Routes"""
from flask import Blueprint, render_template, request, jsonify, current_app
import requests
from datetime import datetime

weather_bp = Blueprint('weather', __name__)

CULTIVATION_ADVICE = {
    'Clear': {
        'advice': 'Excellent day for field work, irrigation, and pesticide application.',
        'suitability': 'high'
    },
    'Clouds': {
        'advice': 'Good for transplanting. Reduce irrigation. Ideal for sowing.',
        'suitability': 'high'
    },
    'Rain': {
        'advice': 'Avoid pesticide/fertilizer application. Check for waterlogging.',
        'suitability': 'low'
    },
    'Drizzle': {
        'advice': 'Light rain - good for germination. Avoid field operations.',
        'suitability': 'medium'
    },
    'Thunderstorm': {
        'advice': 'Avoid all field operations. Protect crops from heavy rain.',
        'suitability': 'low'
    },
    'Mist': {
        'advice': 'Monitor for fungal diseases. Moderate field work possible.',
        'suitability': 'medium'
    },
    'Haze': {
        'advice': 'Normal operations possible. Monitor temperature closely.',
        'suitability': 'medium'
    },
}

@weather_bp.route('/weather', methods=['GET', 'POST'])
def weather():
    city = request.form.get('city') or request.args.get('city') or current_app.config.get('DEFAULT_CITY', 'Bengaluru')
    weather_data = None
    forecast_data = None
    error = None
    
    try:
        api_key = current_app.config.get('WEATHER_API_KEY', '')
        
        if api_key and api_key != 'your_api_key_here':
            # Fetch current weather
            weather_url = current_app.config['WEATHER_API_URL']
            params = {'q': city + ',IN', 'appid': api_key, 'units': 'metric'}
            response = requests.get(weather_url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                condition = data['weather'][0]['main']
                advice_info = CULTIVATION_ADVICE.get(condition, {
                    'advice': 'Monitor weather closely before field operations.',
                    'suitability': 'medium'
                })
                
                weather_data = {
                    'city': data['name'],
                    'country': data['sys']['country'],
                    'temperature': round(data['main']['temp'], 1),
                    'feels_like': round(data['main']['feels_like'], 1),
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'description': data['weather'][0]['description'].title(),
                    'condition': condition,
                    'wind_speed': data['wind']['speed'],
                    'visibility': data.get('visibility', 0) / 1000,
                    'rainfall_1h': data.get('rain', {}).get('1h', 0),
                    'icon': data['weather'][0]['icon'],
                    'cultivation_advice': advice_info['advice'],
                    'suitability': advice_info['suitability'],
                    'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%I:%M %p'),
                    'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%I:%M %p'),
                }
                
                # Fetch 5-day forecast
                forecast_url = current_app.config['FORECAST_API_URL']
                forecast_response = requests.get(forecast_url, params=params, timeout=5)
                
                if forecast_response.status_code == 200:
                    forecast_json = forecast_response.json()
                    forecast_data = []
                    seen_dates = set()
                    
                    for item in forecast_json['list']:
                        date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
                        if date not in seen_dates and len(forecast_data) < 5:
                            seen_dates.add(date)
                            forecast_data.append({
                                'date': datetime.fromtimestamp(item['dt']).strftime('%b %d'),
                                'day': datetime.fromtimestamp(item['dt']).strftime('%A'),
                                'temp_max': round(item['main']['temp_max'], 1),
                                'temp_min': round(item['main']['temp_min'], 1),
                                'humidity': item['main']['humidity'],
                                'description': item['weather'][0]['description'].title(),
                                'condition': item['weather'][0]['main'],
                                'icon': item['weather'][0]['icon'],
                                'rainfall': item.get('rain', {}).get('3h', 0),
                            })
            else:
                error = f"City '{city}' not found. Please check the city name."
        else:
            # Demo data when no API key
            weather_data = _get_demo_weather(city)
            forecast_data = _get_demo_forecast()
            
    except requests.exceptions.ConnectionError:
        error = "Cannot connect to weather service. Check your internet connection."
        weather_data = _get_demo_weather(city)
        forecast_data = _get_demo_forecast()
    except Exception as e:
        error = f"Weather error: {str(e)}"
    
    return render_template('weather.html', 
                           weather=weather_data, 
                           forecast=forecast_data,
                           city=city,
                           error=error)

def _get_demo_weather(city):
    """Demo weather data when API key not set"""
    return {
        'city': city,
        'country': 'IN',
        'temperature': 28.5,
        'feels_like': 30.2,
        'humidity': 65,
        'pressure': 1013,
        'description': 'Partly Cloudy',
        'condition': 'Clouds',
        'wind_speed': 3.5,
        'visibility': 10,
        'rainfall_1h': 0,
        'icon': '02d',
        'cultivation_advice': 'Good conditions for field work. Ideal for transplanting and sowing.',
        'suitability': 'high',
        'sunrise': '06:15 AM',
        'sunset': '06:45 PM',
        'demo': True
    }

def _get_demo_forecast():
    """Demo forecast data"""
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    months = ['May 19', 'May 20', 'May 21', 'May 22', 'May 23']
    conditions = ['Clear', 'Clouds', 'Rain', 'Clouds', 'Clear']
    return [
        {
            'date': months[i], 'day': days[i],
            'temp_max': 32 - i, 'temp_min': 22 + i,
            'humidity': 60 + i*3,
            'description': conditions[i],
            'condition': conditions[i],
            'icon': '01d',
            'rainfall': 0 if conditions[i] != 'Rain' else 12
        }
        for i in range(5)
    ]

@weather_bp.route('/api/weather')
def api_weather():
    """JSON API for weather data"""
    city = request.args.get('city', 'Bengaluru')
    api_key = current_app.config.get('WEATHER_API_KEY', '')
    
    if not api_key or api_key == 'your_api_key_here':
        return jsonify({'success': True, 'data': _get_demo_weather(city), 'demo': True})
    
    try:
        params = {'q': city + ',IN', 'appid': api_key, 'units': 'metric'}
        response = requests.get(current_app.config['WEATHER_API_URL'], params=params, timeout=5)
        if response.status_code == 200:
            return jsonify({'success': True, 'data': response.json()})
        return jsonify({'success': False, 'error': 'City not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
