from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User

    list_display = (
        'id',
        'username',
        'full_name',
        'email',
        'role',
        'phone',
        'specialty',
        'hospital_name',
    )

    list_filter = (
        'role',
        'specialty',
        'is_staff',
        'is_superuser',
    )

    search_fields = (
        'username',
        'full_name',
        'email',
        'phone',
        'hospital_name',
    )

    ordering = ('id',)

    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': (
                'full_name',
                'phone',
                'role',
                'gender',
                'age',
                'specialty',
                'bio',
                'hospital_name',
            )
        }),
    )