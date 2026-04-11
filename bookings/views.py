from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.utils import timezone
from .models import Booking, Payment, BookingCancellation
from .serializers import (
    BookingListSerializer, BookingDetailSerializer,
    BookingCreateSerializer, BookingCancelRequestSerializer
)


class BookingViewSet(viewsets.ModelViewSet):
    """
    Booking management viewset
    Endpoints:
    - GET /api/v1/bookings/ - List my bookings
    - POST /api/v1/bookings/ - Create booking
    - GET /api/v1/bookings/{id}/ - Get booking detail
    - PUT /api/v1/bookings/{id}/ - Update booking (if allowed)
    - DELETE /api/v1/bookings/{id}/ - Delete booking
    - POST /api/v1/bookings/{id}/cancel/ - Cancel booking
    - GET /api/v1/bookings/{id}/receipt/ - Get booking receipt
    """
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'facility']
    ordering_fields = ['start_datetime', 'created_at']
    ordering = ['-start_datetime']
    
    def get_queryset(self):
        """Get bookings for current user"""
        user = self.request.user
        if user.is_admin_user:
            return Booking.objects.all()
        return Booking.objects.filter(user=user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        elif self.action == 'retrieve':
            return BookingDetailSerializer
        return BookingListSerializer
    
    def create(self, request, *args, **kwargs):
        """Create new booking"""
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        
        return Response(
            {
                'message': 'Booking created successfully',
                'booking': BookingDetailSerializer(booking).data
            },
            status=status.HTTP_201_CREATED
        )
    
    def perform_update(self, serializer):
        """Update booking (limited, only certain fields)"""
        booking = self.get_object()
        if booking.user != self.request.user:
            raise permissions.DjangoObjectPermissions()
        
        # Only allow updating special_requests before confirmation
        if booking.status != 'PENDING':
            return Response(
                {'error': 'Cannot update booking in current status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer.save()
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def cancel(self, request, pk=None):
        """Cancel booking"""
        booking = self.get_object()
        
        # Check ownership
        if booking.user != request.user and not request.user.is_admin_user:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if booking can be cancelled
        if not booking.can_be_cancelled():
            return Response(
                {'error': 'Booking cannot be cancelled at this time'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = BookingCancelRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create cancellation record
        cancellation = BookingCancellation.objects.create(
            booking=booking,
            reason=serializer.validated_data['reason'],
            description=serializer.validated_data.get('description', ''),
            cancelled_by=request.user
        )
        
        # Update booking status
        booking.status = 'CANCELLED'
        booking.cancelled_at = timezone.now()
        booking.cancelled_by = request.user
        booking.cancellation_reason = serializer.validated_data.get('description', '')
        booking.save()
        
        # Free up time slot spot
        if booking.time_slot:
            booking.time_slot.booked_spots -= booking.quantity
            booking.time_slot.save()
        
        return Response(
            {
                'message': 'Booking cancelled successfully',
                'cancellation': {
                    'id': str(cancellation.id),
                    'reason': cancellation.reason,
                    'created_at': cancellation.created_at
                }
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def receipt(self, request, pk=None):
        """Get booking receipt"""
        booking = self.get_object()
        
        if booking.user != request.user and not request.user.is_admin_user:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return Response({
            'booking_reference': booking.booking_reference,
            'facility': booking.facility.name,
            'facility_address': booking.facility.address,
            'date': booking.start_datetime.date(),
            'time': f"{booking.start_datetime.time()} - {booking.end_datetime.time()}",
            'participants': booking.number_of_participants,
            'base_amount': booking.base_amount,
            'tax_amount': booking.tax_amount,
            'discount_amount': booking.discount_amount,
            'total_amount': booking.total_amount,
            'currency': booking.currency,
            'status': booking.status,
            'created_at': booking.created_at
        })
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def upcoming(self, request):
        """Get upcoming bookings"""
        bookings = self.get_queryset().filter(
            status__in=['CONFIRMED', 'PAID'],
            start_datetime__gte=timezone.now()
        ).order_by('start_datetime')
        
        serializer = BookingListSerializer(bookings, many=True)
        return Response({
            'count': bookings.count(),
            'bookings': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def past(self, request):
        """Get past bookings"""
        bookings = self.get_queryset().filter(
            end_datetime__lt=timezone.now()
        ).order_by('-end_datetime')
        
        serializer = BookingListSerializer(bookings, many=True)
        return Response({
            'count': bookings.count(),
            'bookings': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def statistics(self, request):
        """Get booking statistics for current user"""
        user_bookings = self.get_queryset()
        
        return Response({
            'total_bookings': user_bookings.count(),
            'confirmed': user_bookings.filter(status='CONFIRMED').count(),
            'paid': user_bookings.filter(status='PAID').count(),
            'cancelled': user_bookings.filter(status='CANCELLED').count(),
            'total_spent': sum(b.total_amount for b in user_bookings.filter(status='PAID')),
            'upcoming': user_bookings.filter(
                status__in=['CONFIRMED', 'PAID'],
                start_datetime__gte=timezone.now()
            ).count()
        })

