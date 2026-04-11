from rest_framework import serializers
from .models import Booking, Payment, BookingCancellation
from users.serializers import UserLightSerializer
from facilities.serializers import FacilityLightSerializer


class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_method', 'status', 'gateway_transaction_id',
            'amount', 'currency', 'platform_fee', 'convenience_fee',
            'initiated_at', 'completed_at'
        ]
        read_only_fields = fields


class BookingListSerializer(serializers.ModelSerializer):
    """Booking list serializer (minimal info)"""
    user = UserLightSerializer(read_only=True)
    facility = FacilityLightSerializer(read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'facility', 'booking_reference', 'start_datetime',
            'end_datetime', 'status', 'total_amount', 'currency', 'created_at'
        ]
        read_only_fields = fields


class BookingDetailSerializer(serializers.ModelSerializer):
    """Booking detail serializer (full info)"""
    user = UserLightSerializer(read_only=True)
    facility = FacilityLightSerializer(read_only=True)
    payment = PaymentSerializer(read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    can_be_cancelled = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'facility', 'booking_reference',
            'date', 'start_time', 'end_time', 'status', 'price_per_unit',
            'quantity', 'base_amount', 'tax_amount', 'discount_amount',
            'total_amount', 'number_of_participants',
            'participant_names', 'special_requests', 'payment',
            'is_upcoming', 'is_past', 'can_be_cancelled',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'facility', 'booking_reference',
            'is_upcoming', 'is_past', 'created_at', 'updated_at'
        ]
    
    def get_can_be_cancelled(self, obj):
        return obj.can_be_cancelled()


class BookingCreateSerializer(serializers.ModelSerializer):
    """Booking creation serializer"""
    
    class Meta:
        model = Booking
        fields = [
            'selectedsport', 'date', 'start_time', 'end_time',
            'price_per_unit', 'quantity', 'base_amount', 'tax_amount',
            'discount_amount', 'total_amount', 'number_of_participants',
            'participant_names', 'special_requests'
        ]
    
    def create(self, validated_data):
        request = self.context.get('request')
        
        # Get or create a PENDING status
        from bookings.models import BookingStatus
        try:
            pending_status = BookingStatus.objects.get(name='PENDING', category='BOOKING')
        except BookingStatus.DoesNotExist:
            raise serializers.ValidationError("PENDING booking status not found. Please run migrations.")
        
        booking = Booking.objects.create(
            user=request.user,
            facility=validated_data['selectedsport'].facility,
            status=pending_status,
            **validated_data
        )
        return booking


class BookingCancellationSerializer(serializers.ModelSerializer):
    """Booking cancellation serializer"""
    cancelled_by = UserLightSerializer(read_only=True)
    
    class Meta:
        model = BookingCancellation
        fields = [
            'id', 'reason', 'description', 'cancelled_by', 'refund_initiated',
            'refund_amount', 'created_at'
        ]
        read_only_fields = ['id', 'cancelled_by', 'created_at']


class BookingCancelRequestSerializer(serializers.Serializer):
    """Serializer for cancel booking request"""
    reason = serializers.CharField(max_length=50, required=True)
    description = serializers.CharField(required=False, allow_blank=True)
    
    def validate_reason(self, value):
        valid_reasons = ['USER_INITIATED', 'FACILITY_CANCELLED', 'ADMIN_CANCELLED', 'PAYMENT_FAILED']
        if value not in valid_reasons:
            raise serializers.ValidationError(f"Invalid reason. Must be one of {valid_reasons}")
        return value
