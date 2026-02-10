# Route Mapper API

A Django REST API to calculate optimal routes between US locations with cost-efficient fuel stops.

## Features
- **Route Calculation**: Uses OSRM for high-performance routing.
- **Fuel Optimization**: Implements a greedy algorithm to find the cheapest fuel stops within a 500-mile range.
- **Geocoding**: Integrates with Nominatim for location resolution.
- **Production Ready**: Clean separation of concerns, comprehensive error handling, and unit tests.

## Installation & Setup

1. **Environment**: Ensure the virtual environment is activated.
   ```powershell
   .\venv\Scripts\activate
   ```

2. **Dependencies**:
   ```powershell
   pip install pandas geopy requests djangorestframework django
   ```

3. **Database Migrations**:
   ```powershell
   python manage.py migrate
   ```

4. **Run Server**:
   ```powershell
   python manage.py runserver
   ```

## API Usage

### Endpoint: `POST /api/route/`

**Request Body:**
```json
{
  "start_location": "New York, NY",
  "end_location": "Los Angeles, CA"
}
```

**Example Response:**
```json
{
  "start_location": "New York, NY",
  "end_location": "Los Angeles, CA",
  "total_distance_miles": 2795.5,
  "estimated_total_fuel_cost": 894.56,
  "fuel_stops": [
    {
      "stop_number": 1,
      "station_name": "Optimal Station A",
      "latitude": 40.123,
      "longitude": -80.456,
      "fuel_price_per_gallon": 3.15,
      "gallons_purchased": 45.0,
      "cost_at_stop": 141.75
    }
  ],
  "route_map": {
    "geometry": { ... },
    "provider": "OSRM"
  }
}
```

## Testing
Run the automated test suite:
```powershell
python manage.py test routing
```
