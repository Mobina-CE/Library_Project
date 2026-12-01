from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    fieldsets = tuple(UserAdmin.fieldsets or ()) + (
        (None, {'fields': ('is_librarian',)}),
    )
    add_fieldsets = tuple(UserAdmin.add_fieldsets or ()) + (
        (None, {'fields': ('is_librarian',)}),
    )


admin.site.register(CustomUser, CustomUserAdmin)
