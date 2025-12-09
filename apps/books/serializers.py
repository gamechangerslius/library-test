from rest_framework import serializers

from .models import Book


class BookSerializer(serializers.ModelSerializer):
    """Serializer for Book model."""

    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "isbn",
            "page_count",
            "available_copies",
            "total_copies",
            "is_available",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_isbn(self, value):
        """Validate ISBN format (13 digits)."""
        if not value.isdigit() or len(value) != 13:
            raise serializers.ValidationError("ISBN must be exactly 13 digits.")
        return value

    def validate(self, attrs):
        """Validate that available_copies doesn't exceed total_copies."""
        available = attrs.get("available_copies", 0)
        total = attrs.get("total_copies", 0)

        # For updates, get current values if not provided
        if self.instance:
            available = attrs.get("available_copies", self.instance.available_copies)
            total = attrs.get("total_copies", self.instance.total_copies)

        if available > total:
            raise serializers.ValidationError(
                {"available_copies": "Available copies cannot exceed total copies."}
            )

        return attrs
