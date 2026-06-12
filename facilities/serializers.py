from rest_framework import serializers
from .models import Facility, SportType, FacilityAmenity, FacilityImage, DocumentType, FacilityDocument, FacilityTimeSlot, FacilityTimeSlotStatus
from users.serializers import UserLightSerializer
from reviews.serializers import FacilityReviewSerializer


class SportTypeSerializer(serializers.ModelSerializer):
    """Sport type serializer"""
    class Meta:
        model = SportType
        fields = ['id', 'name', 'description', 'icon', 'is_active']


class FacilityAmenitySerializer(serializers.ModelSerializer):
    """Facility amenity serializer"""
    class Meta:
        model = FacilityAmenity
        fields = ['id', 'name', 'description', 'is_available']


class FacilityImageSerializer(serializers.ModelSerializer):
    """Facility image serializer"""
    class Meta:
        model = FacilityImage
        fields = ['id', 'image', 'caption', 'is_primary', 'uploaded_at']


class FacilityListSerializer(serializers.ModelSerializer):
    """Facility list serializer (minimal info)"""
    owner = UserLightSerializer(read_only=True)
    sports_types = SportTypeSerializer(many=True, read_only=True)
    primary_image = serializers.SerializerMethodField()
    
    class Meta:
        model = Facility
        fields = [
            'id', 'owner', 'name', 'sports_types', 'address', 'city',
            'avg_pricing', 'total_ratings', 'total_reviews', 'status',
            'opening_time', 'closing_time', 'primary_image'
        ]
        read_only_fields = ['id', 'owner', 'total_ratings', 'total_reviews', 'status']
    
    def get_primary_image(self, obj):
        image = obj.images.filter(is_primary=True).first()
        if image:
            return FacilityImageSerializer(image).data
        return None


class FacilityDetailSerializer(serializers.ModelSerializer):
    """Facility detail serializer (full info)"""
    owner = UserLightSerializer(read_only=True)
    sports_types = SportTypeSerializer(many=True, read_only=True)
    amenities = FacilityAmenitySerializer(many=True, read_only=True)
    images = FacilityImageSerializer(many=True, read_only=True)
    reviews = FacilityReviewSerializer(many=True, read_only=True, source='reviews[:5]')
    
    class Meta:
        model = Facility
        fields = [
            'id', 'owner', 'name', 'description', 'sports_types',
            'address', 'city', 'state', 'postal_code', 'latitude', 'longitude', 'location_link',
            'avg_pricing', 'total_ratings', 'total_reviews', 'total_bookings',
            'status', 'is_verified', 'opening_time', 'closing_time',
            'max_advance_booking_days', 'contact_phone1', 'contact_phone2', 'contact_email',
            'max_concurrent_bookings', 'amenities', 'images', 'reviews',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'owner', 'total_ratings', 'total_reviews', 'total_bookings',
            'status', 'is_verified', 'created_at', 'updated_at'
        ]


class FacilityCreateUpdateSerializer(serializers.ModelSerializer):
    """Facility create/update serializer"""
    sports_type_ids = serializers.PrimaryKeyRelatedField(
        queryset=SportType.objects.all(),
        many=True,
        required=True,
        write_only=True,
        source='sports_types'
    )
    
    class Meta:
        model = Facility
        fields = [
            'name', 'description', 'sports_type_ids', 'address', 'city',
            'state', 'postal_code', 'latitude', 'longitude', 'location_link',
            'avg_pricing', 'opening_time', 'closing_time', 'max_advance_booking_days',
            'contact_phone1', 'contact_phone2', 'contact_email', 'max_concurrent_bookings'
        ]
    
    def create(self, validated_data):
        request = self.context.get('request')
        sports_types = validated_data.pop('sports_types')
        facility = Facility.objects.create(owner=request.user, **validated_data)
        facility.sports_types.set(sports_types)
        return facility


class FacilityLightSerializer(serializers.ModelSerializer):
    """Light facility serializer for nested responses"""
    class Meta:
        model = Facility
        fields = ['id', 'name', 'city', 'avg_pricing', 'total_ratings', 'status']
        read_only_fields = fields


class DocumentTypeSerializer(serializers.ModelSerializer):
    """Document type serializer for facility verification"""
    class Meta:
        model = DocumentType
        fields = [
            'id', 'name', 'display_name', 'description',
            'is_required', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FacilityDocumentSerializer(serializers.ModelSerializer):
    """Facility document serializer"""
    document_type_name = serializers.CharField(source='document_type.display_name', read_only=True)
    verified_by = UserLightSerializer(read_only=True)
    
    class Meta:
        model = FacilityDocument
        fields = [
            'id', 'facility', 'document_type', 'document_type_name',
            'document', 'description', 'is_verified', 'uploaded_at',
            'verified_at', 'verified_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'facility', 'uploaded_at', 'verified_at', 'verified_by']


class FacilityTimeSlotStatusSerializer(serializers.ModelSerializer):
    """Facility time slot status serializer"""
    class Meta:
        model = FacilityTimeSlotStatus
        fields = ['id', 'name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class FacilityTimeSlotSerializer(serializers.ModelSerializer):
    """Facility time slot serializer"""
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    sport_name = serializers.CharField(source='sports_at_facility.sport_type.name', read_only=True, allow_null=True)
    status_name = serializers.CharField(source='status.name', read_only=True)
    
    class Meta:
        model = FacilityTimeSlot
        fields = [
            'id', 'facility', 'facility_name', 'sports_at_facility',
            'sport_name', 'date', 'start_time', 'end_time',
            'status', 'status_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'facility_name', 'sport_name', 'status_name', 'created_at', 'updated_at']
