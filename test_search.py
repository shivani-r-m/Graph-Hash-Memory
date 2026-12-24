import requests
import json

try:
    print("Testing Search API...")
    response = requests.get("http://127.0.0.1:8000/search?query=education")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Status: {response.status_code}")
        print(f"Results found: {len(data.get('results', []))}")
        print("First result:", json.dumps(data.get('results', [])[:1], indent=2))
    else:
        print(f"Error: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"Failed to connect: {e}")
