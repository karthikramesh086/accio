from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'name',
        'role',
        'is_staff'
    )

    fieldsets = UserAdmin.fieldsets + (
        ('Additional information', {
            'fields': ('name', 'role')
        }),
    )