# # Serializers have been migrated to the 'reviews' app
# # See reviews/serializers.py for the FacilityReviewSerializer

    
#     class Meta:
#         model = TimeSlot
#         fields = [
#             'id', 'facility', 'date', 'start_time', 'end_time', 'status',
#             'price', 'available_spots', 'booked_spots', 'is_available',
#             'remaining_spots', 'effective_price', 'can_be_cancelled', 'is_in_past',
#             'created_at', 'updated_at'
#         ]
#         read_only_fields = fields
    
#     def get_can_be_cancelled(self, obj):
#         return obj.can_be_cancelled()


# class TimeSlotCreateUpdateSerializer(serializers.ModelSerializer):
#     """Time slot create/update serializer"""
#     class Meta:
#         model = TimeSlot
#         fields = [
#             'date', 'start_time', 'end_time', 'status', 'price',
#             'available_spots'
#         ]


# class TimeSlotAvailabilitySerializer(serializers.Serializer):
#     """Serializer for checking availability"""
#     facility_id = serializers.UUIDField(required=True)
#     date = serializers.DateField(required=True)


# # Light serializer for nested responses
# class TimeSlotLightSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = TimeSlot
#         fields = ['id', 'date', 'start_time', 'end_time', 'status', 'effective_price']
