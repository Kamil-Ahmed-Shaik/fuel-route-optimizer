from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import patch

class RouteAPITests(APITestCase):
    def test_invalid_locations_returns_400(self):
        url = reverse('route-calculator')
        data = {"start_location": "", "end_location": ""}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('routing.services.map_client.MapClient.geocode')
    @patch('routing.services.map_client.MapClient.get_route')
    def test_short_route_no_stops(self, mock_get_route, mock_geocode):
        # Mock geocoding
        mock_geocode.side_effect = [(40.7128, -74.0060), (40.7306, -73.9352)] # NY to nearby
        # Mock route
        mock_get_route.return_value = {
            "distance_meters": 5000, # 3 miles
            "duration_seconds": 600,
            "geometry": {"type": "LineString", "coordinates": [[-74.006, 40.712], [-73.935, 40.730]]},
            "provider": "OSRM"
        }
        
        url = reverse('route-calculator')
        data = {"start_location": "NY1", "end_location": "NY2"}
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_distance_miles'], 3.11)
        self.assertEqual(len(response.data['fuel_stops']), 0)

    @patch('routing.services.map_client.MapClient.geocode')
    @patch('routing.services.map_client.MapClient.get_route')
    def test_long_route_with_stops(self, mock_get_route, mock_geocode):
        # Mock geocoding (NY to LA approx)
        mock_geocode.side_effect = [(40.7128, -74.0060), (34.0522, -118.2437)]
        # Mock route (2800 miles)
        mock_get_route.return_value = {
            "distance_meters": 4506163, # ~2800 miles
            "duration_seconds": 150000,
            "geometry": {"type": "LineString", "coordinates": [[-74.0, 40.7], [-118.0, 34.0]]},
            "provider": "OSRM"
        }
        
        url = reverse('route-calculator')
        data = {"start_location": "New York, NY", "end_location": "Los Angeles, CA"}
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data['fuel_stops']), 0)
        self.assertGreater(response.data['estimated_total_fuel_cost'], 0)
