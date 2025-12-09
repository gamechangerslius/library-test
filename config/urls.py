"""
URL configuration for Library Management System.
"""

from django.contrib import admin
from django.conf import settings
from django.urls import include, path
from rest_framework import permissions
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

# Swagger imports only if DEBUG = True
if settings.DEBUG:
    from drf_yasg import openapi
    from drf_yasg.views import get_schema_view

    schema_view = get_schema_view(
        openapi.Info(
            title="Library Management API",
            default_version="1.0",
            description="API for managing library books and loans",
        ),
        permission_classes=[permissions.AllowAny],
        public=True,
    )

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),
    # Authentication (JWT)
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Apps
    path("api/auth/", include("apps.users.urls")),
    path("api/books/", include("apps.books.urls")),
    path("api/loans/", include("apps.loans.urls")),
]

# Add Swagger routes only in DEBUG mode
if settings.DEBUG:
    urlpatterns += [
        path(
            "swagger/",
            schema_view.with_ui("swagger", cache_timeout=0),
            name="swagger-ui",
        ),
        path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="redoc"),
    ]
