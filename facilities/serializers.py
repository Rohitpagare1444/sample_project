from rest_framework import serializers
from .models import Facility, SportType, FacilityAmenity, FacilityImage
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
            'price_per_hour', 'rating', 'total_reviews', 'status',
            'opening_time', 'closing_time', 'primary_image'
        ]
        read_only_fields = ['id', 'owner', 'rating', 'total_reviews', 'status']
    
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
            'address', 'city', 'state', 'postal_code', 'latitude', 'longitude',
            'price_per_hour', 'currency', 'rating', 'total_reviews', 'total_bookings',
            'status', 'is_verified', 'opening_time', 'closing_time',
            'max_advance_booking_days', 'contact_phone', 'contact_email',
            'max_concurrent_bookings', 'amenities', 'images', 'reviews',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'owner', 'rating', 'total_reviews', 'total_bookings',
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
            'state', 'postal_code', 'latitude', 'longitude', 'price_per_hour',
            'currency', 'opening_time', 'closing_time', 'max_advance_booking_days',
            'contact_phone', 'contact_email', 'max_concurrent_bookings'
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
        fields = ['id', 'name', 'city', 'price_per_hour', 'rating', 'status']
        read_only_fields = fields
