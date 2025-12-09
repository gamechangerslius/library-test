import logging

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Loan
from .serializers import BorrowSerializer, LoanSerializer, ReturnSerializer

logger = logging.getLogger(__name__)


class BorrowBookView(APIView):
    """
    Borrow a book.

    POST: Borrow a book by providing book_id in request body.
    """

    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["book_id"],
            properties={
                "book_id": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="ID of the book to borrow",
                ),
            },
        ),
        responses={
            201: LoanSerializer,
            400: openapi.Response(
                "Bad Request - Book not available or already borrowed"
            ),
        },
    )
    def post(self, request):
        book_id = request.data.get("book_id")
        logger.info(
            "Borrow request: User %s attempting to borrow book ID: %s",
            request.user.email,
            book_id,
        )

        serializer = BorrowSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        loan = serializer.save()

        logger.info(
            "Book borrowed successfully: User %s borrowed '%s' (Loan ID: %s)",
            request.user.email,
            loan.book.title,
            loan.id,
        )
        return Response(LoanSerializer(loan).data, status=status.HTTP_201_CREATED)


class ReturnBookView(APIView):
    """
    Return a borrowed book.

    POST: Return a book by providing loan_id in request body.
    """

    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["loan_id"],
            properties={
                "loan_id": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="ID of the loan to return",
                ),
            },
        ),
        responses={
            200: LoanSerializer,
            400: openapi.Response(
                "Bad Request - Loan already returned or doesn't belong to user"
            ),
            404: openapi.Response("Not Found - Loan not found"),
        },
    )
    def post(self, request):
        loan_id = request.data.get("loan_id")
        logger.info(
            "Return request: User %s attempting to return loan ID: %s",
            request.user.email,
            loan_id,
        )

        serializer = ReturnSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        loan = serializer.save()

        logger.info(
            "Book returned successfully: User %s returned '%s' (Loan ID: %s)",
            request.user.email,
            loan.book.title,
            loan.id,
        )
        return Response(LoanSerializer(loan).data)


class UserLoansView(ListAPIView):
    """
    List current user's loans.

    GET: Returns all loans for the authenticated user.
    """

    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        logger.debug("Fetching loans for user: %s", self.request.user.email)
        return Loan.objects.filter(user=self.request.user)
