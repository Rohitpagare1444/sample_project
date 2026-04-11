from django.contrib import admin
from .models import FacilityReview


@admin.register(FacilityReview)
class FacilityReviewAdmin(admin.ModelAdmin):
    """Admin interface for facility reviews"""
    list_display = ['id', 'facility', 'reviewer', 'rating', 'sport_type', 'created_at']
    list_filter = ['rating', 'created_at', 'sport_type', 'facility']
    search_fields = ['facility__name', 'review_text', 'reviewer__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Review Information', {
            'fields': ('id', 'facility', 'reviewer', 'booking')
        }),
        ('Content', {
            'fields': ('rating', 'review_text', 'helpful_count')
        }),
        ('Sport Details', {
            'fields': ('sport_type',),
            'description': 'Leave empty for facility-wide review'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return self.readonly_fields + ['facility', 'reviewer', 'booking', 'sport_type']
        return self.readonly_fields
