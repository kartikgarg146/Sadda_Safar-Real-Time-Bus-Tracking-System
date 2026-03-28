import requests
import json

# Test the API endpoint for bus PB001-A (ID: 2)
bus_id = 2
url = f'http://127.0.0.1:8000/api/bus/{bus_id}/location/'

print(f"\n{'='*70}")
print(f"TESTING API ENDPOINT: {url}")
print(f"{'='*70}\n")

try:
    response = requests.get(url)
    print(f"Status Code: {response.status_code}\n")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ API Response:")
        print(json.dumps(data, indent=2))
        
        # Check if enhanced fields are present
        if 'data' in data:
            bus_data = data['data']
            print(f"\n{'='*70}")
            print("ENHANCED FIELDS CHECK:")
            print(f"{'='*70}")
            
            fields_to_check = ['progress', 'current_stop', 'direction', 
                             'distance_covered', 'distance_remaining']
            
            for field in fields_to_check:
                if field in bus_data:
                    print(f"✅ {field}: {bus_data[field]}")
                else:
                    print(f"❌ {field}: MISSING")
    else:
        print(f"❌ Error: {response.text}")
        
except Exception as e:
    print(f"❌ Error: {e}")
