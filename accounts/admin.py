from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'role', 'approval_status', 'is_active', 'created_at',
    )
    list_filter = ('role', 'approval_status', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'telefon')
    list_editable = ('approval_status',)

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Bursa Voiajorilor', {
            'fields': (
                'role', 'approval_status', 'telefon',
                'adresa', 'oras', 'judet', 'nume_crescatorie',
            ),
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Bursa Voiajorilor', {
            'fields': ('role', 'email', 'telefon'),
        }),
    )
