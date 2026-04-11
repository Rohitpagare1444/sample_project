from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.shortcuts import get_object_or_404

from .models import FacilityReview
from .serializers import FacilityReviewSerializer
from facilities.models import Facility, SportType


class FacilityReviewViewSet(viewsets.ModelViewSet):
    """
    API endpoints for facility reviews
    
    Endpoints:
    - GET /api/v1/reviews/ - List all reviews
    - POST /api/v1/reviews/ - Create a new review
    - GET /api/v1/reviews/{id}/ - Get review detail
    - PUT /api/v1/reviews/{id}/ - Update review
    - DELETE /api/v1/reviews/{id}/ - Delete review
    - GET /api/v1/reviews/facility/{facility_id}/ - Get reviews for a facility
    - GET /api/v1/reviews/sport/ - Get sport-specific reviews
    """
    
    queryset = FacilityReview.objects.all()
    serializer_class = FacilityReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['facility', 'sport_type', 'reviewer', 'rating']
    search_fields = ['review_text', 'facility__name', 'sport_type__name']
    ordering_fields = ['rating', 'created_at', 'helpful_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter reviews based on query parameters"""
        queryset = FacilityReview.objects.select_related('facility', 'sport_type', 'reviewer')
        
        # Filter by facility
        facility_id = self.request.query_params.get('facility_id')
        if facility_id:
            queryset = queryset.filter(facility_id=facility_id)
        
        # Filter by sport type
        sport_id = self.request.query_params.get('sport_id')
        if sport_id:
            queryset = queryset.filter(sport_type_id=sport_id)
        
        # Filter facility-wide reviews only
        facility_only = self.request.query_params.get('facility_only')
        if facility_only in ['true', '1']:
            queryset = queryset.filter(sport_type__isnull=True)
        
        # Filter sport-specific reviews only
        sport_only = self.request.query_params.get('sport_only')
        if sport_only in ['true', '1']:
            queryset = queryset.filter(sport_type__isnull=False)
        
        # Filter by minimum rating
        min_rating = self.request.query_params.get('min_rating')
        if min_rating:
            try:
                queryset = queryset.filter(rating__gte=int(min_rating))
            except (ValueError, TypeError):
                pass
        
        return queryset
    
    def perform_create(self, serializer):
        """Add reviewer from authenticated user"""
        serializer.save(reviewer=self.request.user)
    
    def perform_update(self, serializer):
        """Ensure only reviewer or facility owner can update"""
        review = self.get_object()
        if self.request.user != review.reviewer and self.request.user != review.facility.owner:
            raise permissions.PermissionDenied("You do not have permission to edit this review.")
        serializer.save()
    
    def perform_destroy(self, instance):
        """Ensure only reviewer or facility owner can delete"""
        if self.request.user != instance.reviewer and self.request.user != instance.facility.owner:
            raise permissions.PermissionDenied("You do not have permission to delete this review.")
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def facility_reviews(self, request):
        """
        Get all reviews for a specific facility
        Query params: facility_id (required)
        """
        facility_id = request.query_params.get('facility_id')
        if not facility_id:
            return Response(
                {"error": "facility_id query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        facility = get_object_or_404(Facility, id=facility_id)
        reviews = FacilityReview.objects.filter(facility=facility).order_by('-created_at')
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def sport_reviews(self, request):
        """
        Get reviews for a specific sport at a facility
        Query params: facility_id, sport_id (both required)
        """
        facility_id = request.query_params.get('facility_id')
        sport_id = request.query_params.get('sport_id')
        
        if not facility_id or not sport_id:
            return Response(
                {"error": "facility_id and sport_id query parameters are required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        facility = get_object_or_404(Facility, id=facility_id)
        sport_type = get_object_or_404(SportType, id=sport_id)
        
        reviews = FacilityReview.objects.filter(
            facility=facility,
            sport_type=sport_type
        ).order_by('-created_at')
        
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_helpful(self, request, pk=None):
        """
        Mark a review as helpful
        Increments helpful_count
        """
        review = self.get_object()
        review.helpful_count += 1
        review.save(update_fields=['helpful_count'])
        return Response(
            {"message": "Review marked as helpful", "helpful_count": review.helpful_count},
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['get'])
    def user_reviews(self, request):
        """Get all reviews written by current user"""
        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        reviews = FacilityReview.objects.filter(reviewer=request.user).order_by('-created_at')
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
