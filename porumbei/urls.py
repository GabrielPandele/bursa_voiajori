from django.urls import path
from . import views

app_name = 'porumbei'

urlpatterns = [
    path('', views.lista_porumbei, name='lista'),
    path('adauga/', views.adauga_porumbel, name='adauga'),
    path('<int:pk>/', views.detalii_porumbel, name='detalii'),
    path('<int:pk>/editeaza/', views.editeaza_porumbel, name='editeaza'),
    path('<int:pk>/sterge/', views.sterge_porumbel, name='sterge'),
    path('<int:pk>/document/adauga/', views.adauga_document, name='adauga_document'),
    path('<int:pk>/document/<int:doc_pk>/sterge/', views.sterge_document, name='sterge_document'),
]
