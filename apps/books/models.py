from django.db import models


class Book(models.Model):
    """
    Book model containing book information and availability tracking.
    """

    title = models.CharField(max_length=255, db_index=True)
    author = models.CharField(max_length=255, db_index=True)
    isbn = models.CharField(max_length=13, unique=True)
    page_count = models.PositiveIntegerField()
    available_copies = models.PositiveIntegerField(default=1)
    total_copies = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Book"
        verbose_name_plural = "Books"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} by {self.author}"

    @property
    def is_available(self):
        """Check if the book has available copies."""
        return self.available_copies > 0
