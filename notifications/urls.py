from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('api/', views.lista_notificari, name='lista'),
    path('<int:pk>/citita/', views.marcheaza_citita, name='citita'),
    path('citite-toate/', views.marcheaza_toate_citite, name='citite_toate'),
]
