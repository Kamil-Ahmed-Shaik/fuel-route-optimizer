from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RouteRequestSerializer, RouteResponseSerializer
from .services.fuel_optimizer import FuelOptimizer
import logging

logger = logging.getLogger(__name__)

from django.shortcuts import render

class IndexView(APIView):
    """
    Root endpoint to render the UI.
    GET /
    """
    def get(self, request, *args, **kwargs):
        return render(request, 'routing/index.html')

class RouteView(APIView):
    """
    Endpoint for calculating optimal route and fuel stops.
    POST /api/route/
    """
    def post(self, request, *args, **kwargs):
        serializer = RouteRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        start_location = serializer.validated_data['start_location']
        end_location = serializer.validated_data['end_location']
        
        try:
            optimizer = FuelOptimizer()
            result, error = optimizer.get_optimal_route(start_location, end_location)

            if error:
                return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)

            response_serializer = RouteResponseSerializer(result)
            return Response(response_serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            logger.exception("Unexpected error in RouteView")
            return Response(
                {"error": "An unexpected error occurred while calculating the route. " + str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
