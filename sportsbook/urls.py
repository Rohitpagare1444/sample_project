"""
URL configuration for sportsbook project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from users.views import (
    UserViewSet, RoleViewSet,
    UserVerificationViewSet
)
from facilities.views import FacilityViewSet, SportTypeViewSet
from reviews.views import FacilityReviewViewSet
from bookings.views import BookingViewSet

# Create router and register viewsets
router = DefaultRouter()

# User management
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'users', UserViewSet, basename='user')
router.register(r'verifications', UserVerificationViewSet, basename='verification')

# Facility and booking management
router.register(r'sports', SportTypeViewSet, basename='sport')
router.register(r'facilities', FacilityViewSet, basename='facility')
router.register(r'reviews', FacilityReviewViewSet, basename='review')
router.register(r'bookings', BookingViewSet, basename='booking')

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API routes
    path('api/v1/', include(router.urls)),
    
    # JWT Authentication
    path('api/v1/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # DRF browsable API auth
    path('api-auth/', include('rest_framework.urls')),
]

