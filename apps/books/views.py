import logging

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.viewsets import ModelViewSet

from .filters import BookFilter
from .models import Book
from .serializers import BookSerializer

logger = logging.getLogger(__name__)


class BookViewSet(ModelViewSet):
    """
    ViewSet for Book CRUD operations.

    - List/Retrieve: Public access
    - Create/Update/Delete: Admin only
    """

    queryset = Book.objects.all()
    serializer_class = BookSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = BookFilter
    search_fields = ["title", "author", "isbn"]
    ordering_fields = ["title", "author", "created_at"]
    ordering = ["-created_at"]

    def get_permissions(self):
        """
        Return appropriate permissions based on action.
        """
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return [AllowAny()]
