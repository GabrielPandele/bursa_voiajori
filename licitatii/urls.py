from django.urls import path
from . import views

app_name = 'licitatii'

urlpatterns = [
    path('', views.lista_licitatii, name='lista'),
    path('creeaza/', views.creeaza_licitatie, name='creeaza'),
    path('<int:pk>/', views.detalii_licitatie, name='detalii'),
    path('<int:pk>/bid/', views.plaseaza_oferta, name='bid'),
    path('<int:pk>/watch/', views.toggle_watchlist, name='watch'),
]
