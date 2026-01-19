import requests

API_KEY = '48353c24a8070639992d5177111c1cb1'  # OpenWeatherMap API key
BASE_URL = 'http://api.openweathermap.org/data/2.5/weather'

def get_weather_info(city):
    params = {
        'q': city,
        'appid': API_KEY,
        'units': 'metric'
    }
    response = requests.get(BASE_URL, params=params)
    data = response.json()
    
    if data.get('cod') == 200:
        main = data['main']
        weather = data['weather'][0]
        wind = data.get('wind', {})
        return {
            'city': data['name'],
            'description': weather.get('description', 'No description'),
            'temperature': main.get('temp'),
            'humidity': main.get('humidity'),
            'pressure': main.get('pressure'),
            'wind_speed': wind.get('speed')
        }
    else:
        return {'error': data.get('message', 'City not found.')}
