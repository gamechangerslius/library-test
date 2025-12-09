from django.contrib import admin

from .models import Loan


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    """Admin configuration for Loan model."""

    list_display = [
        "user",
        "book",
        "borrowed_date",
        "due_date",
        "returned_date",
        "is_overdue",
    ]
    list_filter = ["borrowed_date", "due_date", "returned_date"]
    search_fields = ["user__email", "user__username", "book__title"]
    ordering = ["-borrowed_date"]
    readonly_fields = ["borrowed_date"]
    raw_id_fields = ["user", "book"]

    def is_overdue(self, obj):
        return obj.is_overdue

    is_overdue.boolean = True
    is_overdue.short_description = "Overdue"
