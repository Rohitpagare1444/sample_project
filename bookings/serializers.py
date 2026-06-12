from rest_framework import serializers
from .models import Booking, Payment, BookingCancellation
from users.serializers import UserLightSerializer
from facilities.serializers import FacilityLightSerializer


class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    class Meta:
        model = Payment
        fields = [
            'id', 'booking', 'payment_method', 'status', 'gateway_transaction_id',
            'gateway_response', 'amount', 'currency', 'platform_fee', 'convenience_fee',
            'initiated_at', 'completed_at', 'failed_at', 'failure_reason', 'idempotency_key'
        ]
        read_only_fields = ['id', 'booking', 'gateway_response', 'initiated_at', 'completed_at', 'failed_at']


class BookingListSerializer(serializers.ModelSerializer):
    """Booking list serializer (minimal info)"""
    user = UserLightSerializer(read_only=True)
    facility = FacilityLightSerializer(read_only=True)
    status_name = serializers.CharField(source='status.name', read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'facility', 'booking_reference', 'date',
            'start_time', 'end_time', 'status', 'status_name', 'total_amount', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'facility', 'booking_reference', 'status', 'status_name', 'created_at']


class BookingDetailSerializer(serializers.ModelSerializer):
    """Booking detail serializer (full info)"""
    user = UserLightSerializer(read_only=True)
    facility = FacilityLightSerializer(read_only=True)
    selectedsport_name = serializers.CharField(source='selectedsport.sport_type.name', read_only=True, allow_null=True)
    payment = PaymentSerializer(read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    can_be_cancelled = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'facility', 'selectedsport', 'selectedsport_name', 'booking_reference',
            'date', 'start_time', 'end_time', 'status', 'price_per_unit',
            'quantity', 'base_amount', 'tax_amount', 'discount_amount',
            'total_amount', 'number_of_participants', 'transaction_id',
            'participant_names', 'special_requests', 'payment', 'is_cancelled',
            'is_upcoming', 'is_past', 'can_be_cancelled',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'facility', 'selectedsport', 'booking_reference',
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
    refund_status_name = serializers.CharField(source='refund_status.name', read_only=True)
    
    class Meta:
        model = BookingCancellation
        fields = [
            'id', 'booking', 'reason', 'cancelled_by', 'cancelled_at',
            'refund_status', 'refund_status_name', 'refund_amount',
            'refund_initiated_at', 'refund_completed_at', 'refund_transaction_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'booking', 'cancelled_by', 'cancelled_at', 'refund_status', 'refund_status_name', 'created_at', 'updated_at']


class BookingCancelRequestSerializer(serializers.Serializer):
    """Serializer for cancel booking request"""
    reason = serializers.CharField(max_length=50, required=True)
    description = serializers.CharField(required=False, allow_blank=True)
    
    def validate_reason(self, value):
        valid_reasons = ['USER_INITIATED', 'FACILITY_CANCELLED', 'ADMIN_CANCELLED', 'PAYMENT_FAILED']
        if value not in valid_reasons:
            raise serializers.ValidationError(f"Invalid reason. Must be one of {valid_reasons}")
        return value
