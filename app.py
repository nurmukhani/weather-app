from flask import Flask, render_template, request
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

def get_european_countries():
    url = "https://restcountries.com/v3.1/region/europe"
    response = requests.get(url)
    countries = response.json()
    countries.sort(key=lambda c: c["name"]["common"])
    return countries

def get_weather(city):
    url = f"http://api.weatherapi.com/v1/current.json"
    params = {"key": WEATHER_API_KEY, "q": city}
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json()
    return None

@app.route("/", methods=["GET", "POST"])
def index():
    countries = get_european_countries()
    country_names = [c["name"]["common"] for c in countries]

    selected_country = None
    info = None

    if request.method == "POST":
        selected_name = request.form.get("country")
        for c in countries:
            if c["name"]["common"] == selected_name:
                capital = c.get("capital", ["N/A"])[0]
                weather_data = get_weather(capital)

                weather = None
                if weather_data:
                    weather = {
                        "temp_c": weather_data["current"]["temp_c"],
                        "condition": weather_data["current"]["condition"]["text"],
                        "icon": weather_data["current"]["condition"]["icon"],
                        "humidity": weather_data["current"]["humidity"],
                        "wind_kph": weather_data["current"]["wind_kph"],
                    }

                info = {
                    "name": c["name"]["common"],
                    "capital": capital,
                    "flag": c["flags"]["png"],
                    "population": f"{c['population']:,}",
                    "weather": weather,
                }
                selected_country = selected_name
                break

    return render_template("index.html",
                           countries=country_names,
                           selected_country=selected_country,
                           info=info)

if __name__ == "__main__":
    app.run(debug=True)