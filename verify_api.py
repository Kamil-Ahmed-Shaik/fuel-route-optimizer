import requests
import json
import sys

def verify_api():
    url = "http://127.0.0.1:8000/api/route/"
    headers = {"Content-Type": "application/json"}
    data = {
        "start_location": "New York, NY",
        "end_location": "Chicago, IL"
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Response Summary:")
            print(f"Start: {data.get('start_location')}")
            print(f"End: {data.get('end_location')}")
            print(f"Distance: {data.get('total_distance_miles')} miles")
            print(f"Fuel Cost: ${data.get('estimated_total_fuel_cost')}")
            print("\nFuel Stops:")
            print(json.dumps(data.get('fuel_stops'), indent=2))
            
            # Don't print the huge route map
            if 'route_map' in data:
                print(f"\nRoute Map geometry points: {len(data['route_map'].get('geometry', {}).get('coordinates', []))}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False

if __name__ == "__main__":
    success = verify_api()
    if not success:
        sys.exit(1)
