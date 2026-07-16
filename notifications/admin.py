from django.contrib import admin
from .models import Notificare


@admin.register(Notificare)
class NotificareAdmin(admin.ModelAdmin):
    list_display = ('id', 'destinatar', 'tip', 'titlu', 'citita', 'created_at')
    list_filter = ('tip', 'citita', 'created_at')
    search_fields = ('destinatar__username', 'titlu')
    readonly_fields = ('created_at',)
