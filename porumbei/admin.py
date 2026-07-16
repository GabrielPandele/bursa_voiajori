from django.contrib import admin
from .models import Porumbel, ImaginePorumbel, VideoPorumbel


class ImagineInline(admin.TabularInline):
    model = ImaginePorumbel
    extra = 1


class VideoInline(admin.TabularInline):
    model = VideoPorumbel
    extra = 1


@admin.register(Porumbel)
class PorumbelAdmin(admin.ModelAdmin):
    list_display = (
        'serie_inel', 'nume', 'sex', 'an_nastere',
        'culoare', 'proprietar', 'vaccinat_paramixoviroza',
    )
    list_filter = ('sex', 'an_nastere', 'vaccinat_paramixoviroza')
    search_fields = ('serie_inel', 'nume', 'proprietar__username')
    inlines = [ImagineInline, VideoInline]
