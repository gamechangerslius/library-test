from django.urls import path

from .views import BorrowBookView, ReturnBookView, UserLoansView

urlpatterns = [
    path("borrow/", BorrowBookView.as_view(), name="loan-borrow"),
    path("return/", ReturnBookView.as_view(), name="loan-return"),
    path("", UserLoansView.as_view(), name="loan-list"),
]
