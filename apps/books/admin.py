from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """Admin configuration for Book model."""

    list_display = [
        "title",
        "author",
        "isbn",
        "available_copies",
        "total_copies",
        "created_at",
    ]
    list_filter = ["author", "created_at"]
    search_fields = ["title", "author", "isbn"]
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "updated_at"]

    fieldsets = (
        (None, {"fields": ("title", "author", "isbn", "page_count")}),
        ("Availability", {"fields": ("available_copies", "total_copies")}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )
