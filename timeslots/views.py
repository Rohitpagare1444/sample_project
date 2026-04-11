# # Views have been migrated to the 'reviews' app
# # See reviews/views.py for the FacilityReviewViewSet

#         elif self.action == 'create' or self.action == 'update' or self.action == 'partial_update':
#             return TimeSlotCreateUpdateSerializer
#         return TimeSlotSerializer
    
#     def create(self, request, *args, **kwargs):
#         """Create time slot (facility owner only)"""
#         facility_id = request.data.get('facility_id')
        
#         if not facility_id:
#             return Response(
#                 {'error': 'facility_id is required'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
        
#         try:
#             facility = Facility.objects.get(id=facility_id)
#         except Facility.DoesNotExist:
#             return Response(
#                 {'error': 'Facility not found'},
#                 status=status.HTTP_404_NOT_FOUND
#             )
        
#         # Check if user is facility owner
#         if facility.owner != request.user:
#             return Response(
#                 {'error': 'Permission denied. You are not the facility owner'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
        
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         time_slot = serializer.save(facility=facility)
        
#         return Response(
#             TimeSlotSerializer(time_slot).data,
#             status=status.HTTP_201_CREATED
#         )
    
#     def perform_update(self, serializer):
#         """Update time slot (only facility owner)"""
#         facility = self.get_object().facility
#         if facility.owner != self.request.user:
#             raise permissions.DjangoObjectPermissions()
#         serializer.save()
    
#     def perform_destroy(self, instance):
#         """Delete time slot (only facility owner)"""
#         if instance.facility.owner != self.request.user:
#             raise permissions.DjangoObjectPermissions()
#         instance.delete()
    
#     @action(detail=False, methods=['get'])
#     def facility_available(self, request):
#         """Get available time slots for a facility on a specific date"""
#         facility_id = request.query_params.get('facility_id')
#         date = request.query_params.get('date')
        
#         if not facility_id:
#             return Response(
#                 {'error': 'facility_id is required'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
        
#         if not date:
#             return Response(
#                 {'error': 'date is required (format: YYYY-MM-DD)'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
        
#         try:
#             facility = Facility.objects.get(id=facility_id)
#         except Facility.DoesNotExist:
#             return Response(
#                 {'error': 'Facility not found'},
#                 status=status.HTTP_404_NOT_FOUND
#             )
        
#         time_slots = TimeSlot.objects.filter(
#             facility=facility,
#             date=date,
#             status='AVAILABLE'
#         ).filter(
#             booked_spots__lt=F('available_spots')
#         ).order_by('start_time')
        
#         serializer = TimeSlotSerializer(time_slots, many=True)
        
#         return Response({
#             'facility': facility.name,
#             'date': date,
#             'available_count': time_slots.count(),
#             'time_slots': serializer.data
#         })

