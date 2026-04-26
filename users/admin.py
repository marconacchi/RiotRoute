from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Profile, Badge, UserBadge


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profilo'


class UserBadgeInline(admin.TabularInline):
    model = UserBadge
    extra = 1
    readonly_fields = ('assigned_at',)


class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline, UserBadgeInline)


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('get_name_display', 'description', 'is_automatic')
    list_filter = ('is_automatic',)


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'assigned_at')
    list_filter = ('badge',)
    search_fields = ('user__username',)