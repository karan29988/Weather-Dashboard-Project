import os
import pandas as pd
from datetime import datetime

CSV_FILE = os.path.join(os.path.dirname(__file__), 'weather_history.csv')

def save_query(weather_data):
    record = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'city': weather_data.get('name'),
        'country': weather_data.get('sys', {}).get('country'),
        'temp_c': weather_data.get('main', {}).get('temp'),
        'feels_like_c': weather_data.get('main', {}).get('feels_like'),
        'humidity': weather_data.get('main', {}).get('humidity'),
        'wind_speed': weather_data.get('wind', {}).get('speed'),
        'pressure': weather_data.get('main', {}).get('pressure'),
        'description': weather_data.get('weather', [{}])[0].get('description', '').title()
    }
    df = pd.DataFrame([record])
    try:
        if not os.path.exists(CSV_FILE):
            df.to_csv(CSV_FILE, index=False)
        else:
            df.to_csv(CSV_FILE, mode='a', header=False, index=False)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def get_history(limit=20):
    if not os.path.exists(CSV_FILE):
        return []
    try:
        df = pd.read_csv(CSV_FILE)
        df_reversed = df.iloc[::-1].head(limit)
        df_reversed = df_reversed.fillna('')
        return df_reversed.to_dict(orient='records')
    except Exception as e:
        print(f"Error: {e}")
        return []

def clear_history():
    try:
        if os.path.exists(CSV_FILE):
            os.remove(CSV_FILE)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def get_analytics():
    default_stats = {
        'total_queries': 0,
        'most_popular_city': 'N/A',
        'avg_temp_c': 'N/A',
        'max_temp_c': 'N/A',
        'max_temp_city': 'N/A',
        'min_temp_c': 'N/A',
        'min_temp_city': 'N/A',
        'avg_humidity': 'N/A'
    }
    if not os.path.exists(CSV_FILE):
        return default_stats
    try:
        df = pd.read_csv(CSV_FILE)
        if df.empty:
            return default_stats
        total_queries = len(df)
        mode_series = df['city'].mode()
        most_popular = mode_series.iloc[0] if not mode_series.empty else 'N/A'
        avg_temp = round(df['temp_c'].mean(), 1) if 'temp_c' in df.columns else 'N/A'
        avg_humidity = round(df['humidity'].mean(), 1) if 'humidity' in df.columns else 'N/A'
        max_temp = 'N/A'
        max_city = 'N/A'
        min_temp = 'N/A'
        min_city = 'N/A'
        if 'temp_c' in df.columns and not df['temp_c'].isnull().all():
            max_idx = df['temp_c'].idxmax()
            max_temp = round(df.loc[max_idx, 'temp_c'], 1)
            max_city = df.loc[max_idx, 'city']
            min_idx = df['temp_c'].idxmin()
            min_temp = round(df.loc[min_idx, 'temp_c'], 1)
            min_city = df.loc[min_idx, 'city']
        return {
            'total_queries': total_queries,
            'most_popular_city': most_popular,
            'avg_temp_c': avg_temp,
            'max_temp_c': max_temp,
            'max_temp_city': max_city,
            'min_temp_c': min_temp,
            'min_temp_city': min_city,
            'avg_humidity': avg_humidity
        }
    except Exception as e:
        print(f"Error: {e}")
        return default_stats
