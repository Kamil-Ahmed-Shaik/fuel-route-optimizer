from django.urls import path
from .views import RouteView, IndexView

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('route/', RouteView.as_view(), name='route-calculator'),
]
