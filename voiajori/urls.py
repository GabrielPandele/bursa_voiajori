"""
URL configuration for voiajori project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from django.views.generic import TemplateView

from licitatii.models import Licitatie
from porumbei.models import Porumbel
from accounts.models import User
from django.db.models import Max


def home_view(request):
    licitatii_active = Licitatie.objects.filter(
        status=Licitatie.Status.ACTIVA,
    ).select_related('porumbel', 'vanzator').prefetch_related('porumbel__imagini')[:6]

    # Hall of Fame — top 5 licitații finalizate, ordonate descrescător după preț
    hall_of_fame = Licitatie.objects.filter(
        status=Licitatie.Status.FINALIZATA,
        castigator__isnull=False,
    ).select_related('porumbel', 'vanzator', 'castigator').prefetch_related(
        'porumbel__imagini'
    ).order_by('-pret_curent')[:5]

    return render(request, 'home.html', {
        'licitatii_active': licitatii_active,
        'hall_of_fame': hall_of_fame,
        'total_licitatii': Licitatie.objects.filter(status=Licitatie.Status.ACTIVA).count(),
        'total_porumbei': Porumbel.objects.count(),
        'total_utilizatori': User.objects.filter(is_active=True).exclude(is_superuser=True).count(),
    })


urlpatterns = [
    path('', home_view, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('porumbei/', include('porumbei.urls')),
    path('licitatii/', include('licitatii.urls')),
    path('notificari/', include('notifications.urls')),
    path('comunitate/', include('comunitate.urls')),
    path('termeni/', TemplateView.as_view(template_name='pagini/termeni.html'), name='termeni'),
    path('confidentialitate/', TemplateView.as_view(template_name='pagini/confidentialitate.html'), name='confidentialitate'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
