from django.contrib import admin
from .models import Anunt


@admin.register(Anunt)
class AnuntAdmin(admin.ModelAdmin):
    list_display = ('titlu', 'categorie', 'fixat', 'activ', 'created_at')
    list_filter = ('categorie', 'fixat', 'activ')
    list_editable = ('fixat', 'activ')
    search_fields = ('titlu', 'continut')
    ordering = ('-created_at',)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.autor = request.user
        super().save_model(request, obj, form, change)
