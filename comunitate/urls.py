from django.urls import path
from . import views

app_name = 'comunitate'

urlpatterns = [
    path('', views.feed_view, name='feed'),
    path('utilizatori/', views.utilizatori_view, name='utilizatori'),
]
