from django.contrib import admin
from .models import Category, Item, Match, UserProfile

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']
    ordering = ['name']

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'status', 'user', 'location_lost_found', 'date_lost_found', 'created_at']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['title', 'description', 'location_lost_found']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['lost_item', 'found_item', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

