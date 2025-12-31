from django.contrib import admin

from .models import Song


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "artist", "created_at")
    list_display_links = ("id", "title")
    search_fields = ("title", "artist")
    ordering = ("-created_at",)

