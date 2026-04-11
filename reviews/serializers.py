from rest_framework import serializers
from .models import FacilityReview
from users.models import User


class ReviewerSerializer(serializers.ModelSerializer):
    """Serializer for reviewer information"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'profile_image']
        read_only_fields = ['id', 'username', 'email', 'profile_image']


class FacilityReviewSerializer(serializers.ModelSerializer):
    """Serializer for facility reviews"""
    reviewer = ReviewerSerializer(read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    sport_type_name = serializers.CharField(source='sport_type.name', read_only=True, allow_null=True)
    
    class Meta:
        model = FacilityReview
        fields = [
            'id',
            'facility',
            'facility_name',
            'booking',
            'sport_type',
            'sport_type_name',
            'reviewer',
            'rating',
            'review_text',
            'helpful_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'helpful_count', 'created_at', 'updated_at', 'reviewer']
    
    def create(self, validated_data):
        """Add reviewer from request context"""
        validated_data['reviewer'] = self.context['request'].user
        return super().create(validated_data)
