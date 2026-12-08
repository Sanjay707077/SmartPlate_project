import requests
import json
import os
import json
import requests

# --- Load API credentials safely ---
config_path = os.path.join(os.path.dirname(__file__), "config.json")

# Check if config.json exists
if not os.path.exists(config_path):
    print("❌ config.json not found! Please create it in the same folder as check.py.")
    print("Example:")
    print('{\n  "api_id": "384368aa",\n  "api_key": "71518d47d8ed7db6fb122dcfb631a8ee"\n}')
    exit(1)

# Read credentials
with open(config_path, "r") as f:
    creds = json.load(f)

API_ID = creds.get("api_id")
API_KEY = creds.get("api_key")

# --- Validate that credentials are not empty ---
if not API_ID or not API_KEY:
    print("❌ Missing API credentials in config.json!")
    print('Please ensure it contains "api_id" and "api_key" fields.')
    exit(1)

# --- Prepare test query ---
query = "1 apple"
url = "https://api.edamam.com/api/nutrition-data"

params = {
    "app_id": API_ID,
    "app_key": API_KEY,
    "ingr": query
}

# --- Test API ---
print("🔍 Testing Edamam API connection...")
response = requests.get(url, params=params)

if response.status_code == 200:
    data = response.json()
    print("✅ API Working!")
    print(f"🍎 Calories in '{query}': {data.get('calories', 0)} kcal")
else:
    print("❌ API Request Failed!")
    print(f"Status code: {response.status_code}")
    print(response.text)
