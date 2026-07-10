import os
import requests
from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv
import storage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

def generate_forecast_chart(forecast_list, temp_symbol):
    times = []
    temps = []
    for item in forecast_list[:8]:
        dt_txt = item.get('dt_txt', '')
        try:
            time_str = dt_txt.split(' ')[1][:5]
        except Exception:
            time_str = dt_txt
        times.append(time_str)
        temps.append(item.get('main', {}).get('temp', 0))

    plt.clf()
    plt.close('all')
    fig, ax = plt.subplots(figsize=(6.5, 2.5), facecolor='none')
    ax.set_facecolor('none')
    ax.plot(times, temps, color='#06b6d4', marker='o', linewidth=2.5, markersize=5, markerfacecolor='#8b5cf6', markeredgecolor='#06b6d4')
    ax.spines['bottom'].set_color((1, 1, 1, 0.15))
    ax.spines['left'].set_color((1, 1, 1, 0.15))
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, color=(1, 1, 1, 0.05), linestyle='--', linewidth=0.8)
    ax.tick_params(colors='#94a3b8', labelsize=8.5)
    ax.set_ylabel(f"Temp ({temp_symbol})", color='#94a3b8', fontsize=9.5, labelpad=5)
    ax.set_title("24-Hour Temperature Forecast", color='#f8fafc', fontsize=11, fontweight='semibold', pad=12)
    plt.tight_layout()
    chart_dir = os.path.join(app.static_folder, 'charts')
    os.makedirs(chart_dir, exist_ok=True)
    chart_path = os.path.join(chart_dir, 'forecast_trend.png')
    plt.savefig(chart_path, transparent=True, dpi=150)
    plt.close(fig)

def parse_5day_forecast(forecast_list):
    days = []
    for item in forecast_list:
        dt_txt = item.get('dt_txt', '')
        if "12:00:00" in dt_txt:
            try:
                from datetime import datetime
                dt = datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S")
                day_name = dt.strftime("%a")
                date_formatted = dt.strftime("%b %d")
            except Exception:
                day_name = "Day"
                date_formatted = dt_txt.split(' ')[0]
            days.append({
                'day': day_name,
                'date': date_formatted,
                'temp': MathRound(item.get('main', {}).get('temp', 0)),
                'condition': item.get('weather', [{}])[0].get('main', 'Clouds'),
                'description': item.get('weather', [{}])[0].get('description', '').title()
            })
    if not days:
        for idx, item in enumerate(forecast_list):
            if idx % 8 == 0 and len(days) < 5:
                dt_txt = item.get('dt_txt', '')
                try:
                    from datetime import datetime
                    dt = datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S")
                    day_name = dt.strftime("%a")
                    date_formatted = dt.strftime("%b %d")
                except Exception:
                    day_name = "Day"
                    date_formatted = dt_txt
                days.append({
                    'day': day_name,
                    'date': date_formatted,
                    'temp': MathRound(item.get('main', {}).get('temp', 0)),
                    'condition': item.get('weather', [{}])[0].get('main', 'Clouds'),
                    'description': item.get('weather', [{}])[0].get('description', '').title()
                })
    return days

def MathRound(val):
    try:
        return int(round(val))
    except Exception:
        return 0

app.jinja_env.filters['round'] = MathRound

@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    weather_data = None
    forecast_days = []
    chart_exists = False
    city = request.args.get("city", "").strip()
    units = request.args.get("units", "metric").strip()
    if units not in ["metric", "imperial"]:
        units = "metric"
    temp_symbol = "°C" if units == "metric" else "°F"
    wind_symbol = "m/s" if units == "metric" else "mph"

    if request.method == "POST" and request.form.get("action") == "clear":
        storage.clear_history()
        chart_path = os.path.join(app.static_folder, 'charts', 'forecast_trend.png')
        if os.path.exists(chart_path):
            try:
                os.remove(chart_path)
            except Exception:
                pass
        return redirect(url_for("index", units=units))

    if city:
        if not API_KEY or API_KEY == "your_api_key_here":
            error = "OpenWeatherMap API Key is missing. Please configure it in the .env file."
        else:
            current_params = {"q": city, "appid": API_KEY, "units": units}
            try:
                current_res = requests.get(BASE_URL, params=current_params, timeout=10)
                if current_res.status_code == 200:
                    weather_data = current_res.json()
                    db_log_data = weather_data.copy()
                    if units == "imperial":
                        db_log_data['main']['temp'] = (weather_data['main']['temp'] - 32) * 5/9
                        db_log_data['main']['feels_like'] = (weather_data['main']['feels_like'] - 32) * 5/9
                        db_log_data['wind']['speed'] = weather_data['wind']['speed'] * 0.44704
                    storage.save_query(db_log_data)
                    forecast_params = {"q": city, "appid": API_KEY, "units": units}
                    forecast_res = requests.get(FORECAST_URL, params=forecast_params, timeout=10)
                    if forecast_res.status_code == 200:
                        forecast_json = forecast_res.json()
                        forecast_list = forecast_json.get('list', [])
                        generate_forecast_chart(forecast_list, temp_symbol)
                        chart_exists = True
                        forecast_days = parse_5day_forecast(forecast_list)
                elif current_res.status_code == 404:
                    error = f"City '{city}' not found. Please double-check the spelling."
                elif current_res.status_code == 401:
                    error = "Invalid API Key. Please verify your OpenWeatherMap credentials."
                else:
                    error_msg = current_res.json().get("message", "Failed to retrieve weather data.")
                    error = f"API Error: {error_msg.title()}"
            except requests.RequestException as e:
                error = f"Network Error: Unable to reach OpenWeatherMap API ({str(e)})."

    history = storage.get_history(limit=10)
    analytics = storage.get_analytics()
    if units == "imperial" and analytics['total_queries'] > 0:
        def c_to_f(c_val):
            if c_val == 'N/A': return 'N/A'
            try:
                return round((c_val * 9/5) + 32, 1)
            except Exception:
                return 'N/A'
        analytics['avg_temp_c'] = c_to_f(analytics['avg_temp_c'])
        analytics['max_temp_c'] = c_to_f(analytics['max_temp_c'])
        analytics['min_temp_c'] = c_to_f(analytics['min_temp_c'])

    return render_template(
        "index.html",
        weather=weather_data,
        forecast=forecast_days,
        history=history,
        analytics=analytics,
        error=error,
        city=city,
        units=units,
        temp_symbol=temp_symbol,
        wind_symbol=wind_symbol,
        chart_exists=chart_exists
    )

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
