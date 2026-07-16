from django.urls import path
from licitatii.consumers import LicitatieConsumer
from notifications.consumers import NotificariConsumer

websocket_urlpatterns = [
    path('ws/licitatie/<int:pk>/', LicitatieConsumer.as_asgi()),
    path('ws/notificari/', NotificariConsumer.as_asgi()),
]
