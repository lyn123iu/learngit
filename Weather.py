import requests
import argparse

API_KEY = "028e7a720ded410b8e438e914446b5a3"
CITY_API = "https://geoapi.qweather.com/v2/city/lookup"
WEATHER_API = "https://devapi.qweather.com/v7/weather/now"
FORECAST_API = "https://devapi.qweather.com/v7/weather/3d"


def get_city_id(city_name):
    """获取城市ID"""
    params = {'location': city_name, 'key': API_KEY}
    resp = requests.get(CITY_API, params=params, timeout=10)
    data = resp.json()
    if data.get('code') == '200' and data.get('location'):
        return data['location'][0]['id'], data['location'][0]['name']
    return None, None


def get_weather(city_id):
    """获取实时天气"""
    params = {'location': city_id, 'key': API_KEY}
    resp = requests.get(WEATHER_API, params=params, timeout=10)
    data = resp.json()
    return data.get('now', {}) if data.get('code') == '200' else None


def get_forecast(city_id, days=3):
    """获取天气预报"""
    params = {'location': city_id, 'key': API_KEY}
    resp = requests.get(FORECAST_API, params=params, timeout=10)
    data = resp.json()
    return data.get('daily', [])[:days] if data.get('code') == '200' else None


def display_weather(city_name, weather):
    """格式化输出天气"""
    print(f"城市：{city_name}")
    print(f"温度：{weather.get('temp', 'N/A')}°C")
    print(f"天气：{weather.get('text', 'N/A')}")
    print(f"风向：{weather.get('windDir', 'N/A')}")
    print(f"湿度：{weather.get('humidity', 'N/A')}%")


def display_forecast(city_name, forecast):
    """格式化输出预报"""
    print(f"{city_name} 天气预报")
    for day in forecast:
        print(f"{day.get('fxDate')} | {day.get('tempMin')}°C~{day.get('tempMax')}°C | {day.get('textDay')}")


def main():
    parser = argparse.ArgumentParser(description='CLI 天气查询工具')
    parser.add_argument('-c', '--city', type=str, default='北京', help='城市名称')
    parser.add_argument('-f', '--forecast', action='store_true', help='显示天气预报')
    parser.add_argument('-d', '--days', type=int, default=3, choices=[1,2,3], help='预报天数')
    args = parser.parse_args()

    city_id, city_name = get_city_id(args.city)
    if not city_id:
        print(f"未找到城市：{args.city}")
        return

    weather = get_weather(city_id)
    display_weather(city_name, weather)

    if args.forecast:
        forecast = get_forecast(city_id, args.days)
        display_forecast(city_name, forecast)


if __name__ == '__main__':
    main()