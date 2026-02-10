import logging
import sys
import os
import django

# Setup Django standalone
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'route_mapper.settings')
django.setup()

from routing.services.map_client import MapClient

logging.basicConfig(level=logging.DEBUG)

def test_geocoding():
    client = MapClient()
    location = "New York, NY"
    print(f"Testing geocoding for: {location}")
    coords = client.geocode(location)
    print(f"Result: {coords}")
    
    location2 = "Philadelphia, PA"
    print(f"Testing geocoding for: {location2}")
    coords2 = client.geocode(location2)
    print(f"Result: {coords2}")

if __name__ == "__main__":
    test_geocoding()
