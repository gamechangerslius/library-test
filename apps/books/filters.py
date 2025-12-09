from django_filters import rest_framework as filters

from .models import Book


class BookFilter(filters.FilterSet):
    """Filter for Book model."""

    author = filters.CharFilter(lookup_expr="icontains")
    title = filters.CharFilter(lookup_expr="icontains")
    available = filters.BooleanFilter(method="filter_available")

    class Meta:
        model = Book
        fields = ["author", "title"]

    def filter_available(self, queryset, name, value):
        """Filter books by availability."""
        if value is True:
            return queryset.filter(available_copies__gt=0)
        elif value is False:
            return queryset.filter(available_copies=0)
        return queryset
