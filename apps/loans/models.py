from django.conf import settings
from django.db import models
from django.utils import timezone


class Loan(models.Model):
    """
    Loan model to track which user borrowed which book and when.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="loans"
    )
    book = models.ForeignKey(
        "books.Book", on_delete=models.CASCADE, related_name="loans"
    )
    borrowed_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    returned_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Loan"
        verbose_name_plural = "Loans"
        ordering = ["-borrowed_date"]

    def __str__(self):
        return f"{self.user.email} - {self.book.title}"

    @property
    def is_returned(self):
        """Check if the book has been returned."""
        return self.returned_date is not None

    @property
    def is_overdue(self):
        """Check if the loan is overdue."""
        if self.is_returned:
            return False
        return timezone.now() > self.due_date
