import requests
import logging

logger = logging.getLogger(__name__)

class MapClient:
    OSRM_BASE_URL = "http://router.project-osrm.org/route/v1/driving/"
    NOMINATIM_BASE_URL = "https://nominatim.openstreetmap.org/search"

    def __init__(self):
        self.session = requests.Session()
        # Nominatim requires a user-agent
        self.headers = {
            "User-Agent": "RouteMapperProject/1.0 (contact: shaik.developer@gmail.com)"
        }

    def geocode(self, query):
        """Geocodes a location string (e.g., 'New York, NY') to (lat, lon)."""
        logger.info(f"Geocoding: {query}")
        params = {
            "q": query,
            "format": "json",
            "limit": 1,
            "countrycodes": "us"
        }
        try:
            response = self.session.get(self.NOMINATIM_BASE_URL, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            if not data:
                return None
            return float(data[0]["lat"]), float(data[0]["lon"])
        except Exception as e:
            logger.error(f"Geocoding error for {query}: {e}")
            return None

    def get_route(self, start_coords, end_coords):
        """
        Gets route from OSRM.
        start_coords/end_coords should be (lat, lon).
        OSRM expects coordinates as 'lon,lat;lon,lat'.
        """
        coords_str = f"{start_coords[1]},{start_coords[0]};{end_coords[1]},{end_coords[0]}"
        url = f"{self.OSRM_BASE_URL}{coords_str}"
        params = {
            "overview": "full",
            "geometries": "geojson",
            "steps": "true"
        }
        try:
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            if data.get("code") != "Ok":
                return None
            
            route = data["routes"][0]
            return {
                "distance_meters": route["distance"],
                "duration_seconds": route["duration"],
                "geometry": route["geometry"],
                "provider": "OSRM"
            }
        except Exception as e:
            logger.error(f"OSRM Routing error: {e}")
            return None
