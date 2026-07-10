# Atmosphere - Web Weather Dashboard (Flask + Pandas)

Atmosphere is a premium, modern, responsive live weather dashboard web application built in Python. It fetches real-time meteorological metrics from the OpenWeatherMap API, uses Pandas to log and persist query history to a local CSV database, and renders a stunning web interface with custom CSS styles (dark mode and glassmorphism).

## Features

- **Real-time Weather Metrics**: Get live temperature, feels-like temperature, humidity, wind speed, pressure, and descriptions.
- **Dynamic CSS UI**: A premium, responsive interface featuring glassmorphic components, glowing status tags, floating background gradients, and micro-animations.
- **History Tracking**: Uses **Pandas** to log weather queries automatically to a local CSV database (`weather_history.csv`) and displays the last 15 queries dynamically in the browser.
- **Log Management**: Quick button to clear history from the database with double-confirmation.
- **Fast Navigation Chips**: Pre-configured quick-search chips for popular world cities (London, New York, Tokyo, Sydney, Paris).
- **Responsive Layout**: Fluid flex and grid layouts designed to fit nicely on both desktop monitors and mobile devices.

---

## Technology Stack

- **Backend**: Python 3, Flask, Requests, Pandas, python-dotenv
- **Frontend**: Semantic HTML5, Vanilla CSS3, JavaScript (ES6+), Lucide Icons

---

## Setup & Running Locally

### 1. Configure the API Key
Get a free API key from [OpenWeatherMap API](https://openweathermap.org/api) (Current Weather Data API).
Open the `.env` file in the project folder and paste your key:
```env
OPENWEATHER_API_KEY=your_actual_api_key_here
```

### 2. Install Dependencies
Make sure Python is installed. Open your terminal in this directory and create a virtual environment:

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the Application
Start the Flask local development server:
```bash
python app.py
```
Open your browser and navigate to:
[http://127.0.0.1:5000](http://127.0.0.1:5000)
