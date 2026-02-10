from rest_framework import serializers

class RouteRequestSerializer(serializers.Serializer):
    start_location = serializers.CharField(required=True, help_text="Start location (e.g., 'New York, NY')")
    end_location = serializers.CharField(required=True, help_text="End location (e.g., 'Los Angeles, CA')")

class FuelStopSerializer(serializers.Serializer):
    stop_number = serializers.IntegerField()
    station_name = serializers.CharField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    fuel_price_per_gallon = serializers.FloatField()
    gallons_purchased = serializers.FloatField()
    cost_at_stop = serializers.FloatField()

class RouteResponseSerializer(serializers.Serializer):
    start_location = serializers.CharField()
    end_location = serializers.CharField()
    total_distance_miles = serializers.FloatField()
    estimated_total_fuel_cost = serializers.FloatField()
    fuel_stops = FuelStopSerializer(many=True)
    route_map = serializers.DictField()
