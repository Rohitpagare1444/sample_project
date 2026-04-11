from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Avg
from django_filters.rest_framework import DjangoFilterBackend
from .models import Facility, SportType
from reviews.models import FacilityReview
from .serializers import (
    FacilityListSerializer, FacilityDetailSerializer,
    FacilityCreateUpdateSerializer, SportTypeSerializer
)
from reviews.serializers import FacilityReviewSerializer


class SportTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    SportType viewset - read-only
    Endpoints:
    - GET /api/v1/sports/ - List all sports
    - GET /api/v1/sports/{id}/ - Get sport detail
    """
    queryset = SportType.objects.filter(is_active=True)
    serializer_class = SportTypeSerializer
    permission_classes = [permissions.AllowAny]


class FacilityViewSet(viewsets.ModelViewSet):
    """
    Facility management viewset
    Endpoints:
    - GET /api/v1/facilities/ - List facilities (with filtering)
    - POST /api/v1/facilities/ - Create facility (facility owners only)
    - GET /api/v1/facilities/{id}/ - Get facility detail
    - PUT /api/v1/facilities/{id}/ - Update facility (owner only)
    - DELETE /api/v1/facilities/{id}/ - Delete facility (owner only)
    - GET /api/v1/facilities/{id}/reviews/ - Get facility reviews
    - POST /api/v1/facilities/{id}/review/ - Post review
    - GET /api/v1/facilities/{id}/availability/ - Check availability
    """
    queryset = Facility.objects.filter(status='ACTIVE')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['city', 'status']
    search_fields = ['name', 'description', 'city', 'sports_types__name']
    ordering_fields = ['rating', 'price_per_hour', 'created_at']
    ordering = ['-rating', 'price_per_hour']
    
    def get_serializer_class(self):
        if self.action == 'create' or self.action == 'update' or self.action == 'partial_update':
            return FacilityCreateUpdateSerializer
        elif self.action == 'retrieve':
            return FacilityDetailSerializer
        return FacilityListSerializer
    
    def perform_create(self, serializer):
        """Create facility (set owner as current user)"""
        serializer.save(owner=self.request.user)
    
    def perform_update(self, serializer):
        """Update facility (only if user is owner)"""
        if self.get_object().owner != self.request.user:
            raise permissions.DjangoObjectPermissions()
        serializer.save()
    
    def perform_destroy(self, instance):
        """Delete facility (only if user is owner)"""
        if instance.owner != self.request.user:
            raise permissions.DjangoObjectPermissions()
        instance.delete()
    
    @action(detail=True, methods=['get'], permission_classes=[permissions.AllowAny])
    def reviews(self, request, pk=None):
        """Get facility reviews"""
        facility = self.get_object()
        reviews = facility.reviews.all()
        
        # Pagination
        page = request.query_params.get('page', 1)
        limit = request.query_params.get('limit', 10)
        
        serializer = FacilityReviewSerializer(reviews, many=True)
        return Response({
            'count': reviews.count(),
            'average_rating': facility.rating,
            'total_reviews': facility.total_reviews,
            'results': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def review(self, request, pk=None):
        """Post review for facility"""
        facility = self.get_object()
        
        # Check if user has already reviewed
        existing_review = FacilityReview.objects.filter(
            facility=facility,
            reviewer=request.user
        ).first()
        
        if existing_review:
            return Response(
                {'error': 'You have already reviewed this facility'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = FacilityReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(facility=facility, reviewer=request.user)
        
        # Update facility rating
        avg_rating = facility.reviews.aggregate(Avg('rating'))['rating__avg'] or 0
        facility.rating = avg_rating
        facility.total_reviews = facility.reviews.count()
        facility.save()
        
        return Response(
            {
                'message': 'Review posted successfully',
                'review': FacilityReviewSerializer(review).data
            },
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['get'], permission_classes=[permissions.AllowAny])
    def availability(self, request, pk=None):
        """Check facility availability for a date"""
        facility = self.get_object()
        date = request.query_params.get('date')
        
        if not date:
            return Response(
                {'error': 'Date parameter is required (format: YYYY-MM-DD)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from facilities.models import FacilityTimeSlot, FacilityTimeSlotStatus
        
        # Get available time slots for the facility on the given date
        available_status = FacilityTimeSlotStatus.objects.filter(name='AVAILABLE').first()
        
        time_slots = FacilityTimeSlot.objects.filter(
            facility=facility,
            date=date,
            status=available_status
        ).select_related('sports_at_facility', 'sports_at_facility__sport_type').order_by('start_time')
        
        slots_data = []
        for slot in time_slots:
            slots_data.append({
                'id': str(slot.id),
                'sport': slot.sports_at_facility.sport_type.name if slot.sports_at_facility else 'N/A',
                'start_time': str(slot.start_time),
                'end_time': str(slot.end_time),
                'status': slot.status.name if slot.status else 'UNKNOWN',
                'created_at': slot.created_at.isoformat()
            })
        
        return Response({
            'facility': facility.name,
            'date': date,
            'available_slots': len(time_slots),
            'time_slots': slots_data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def search(self, request):
        """Search facilities by location, sport, price, etc."""
        location = request.query_params.get('location')
        sport_type = request.query_params.get('sport')
        max_price = request.query_params.get('max_price')
        min_rating = request.query_params.get('min_rating')
        
        queryset = self.get_queryset()
        
        if location:
            queryset = queryset.filter(
                Q(city__icontains=location) |
                Q(address__icontains=location)
            )
        
        if sport_type:
            queryset = queryset.filter(sports_types__name__icontains=sport_type)
        
        if max_price:
            queryset = queryset.filter(price_per_hour__lte=max_price)
        
        if min_rating:
            queryset = queryset.filter(rating__gte=min_rating)
        
        serializer = FacilityListSerializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })

