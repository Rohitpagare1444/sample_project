from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Role, UserPreferences, UserVerification,
    UserBookingStats
)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Role Information', {
            'fields': ('id', 'name', 'description', 'permissions', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'get_role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_email_verified', 'is_phone_verified', 'created_at']
    search_fields = ['username', 'email', 'phone_number', 'first_name', 'last_name']
    readonly_fields = ['id', 'username', 'created_at', 'updated_at', 'last_password_changed']
    
    fieldsets = (
        ('Account Information', {
            'fields': ('id', 'username', 'email', 'password', 'first_name', 'last_name')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'bio', 'profile_image')
        }),
        ('Role & Permissions', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser')
        }),
        ('Verification Status', {
            'fields': ('is_email_verified', 'is_phone_verified')
        }),
        ('Security', {
            'fields': ('otp_enabled', 'otp_secret', 'login_attempts', 'locked_until', 'last_login_ip', 'last_login_device'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_password_changed', 'last_login'),
            'classes': ('collapse',)
        }),
    )
    
    def get_role(self, obj):
        return obj.role.name if obj.role else 'N/A'
    get_role.short_description = 'Role'


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user_email', 'email_notifications', 'sms_notifications', 'push_notifications', 'updated_at']
    list_filter = ['email_notifications', 'sms_notifications', 'push_notifications', 'updated_at']
    search_fields = ['user__email', 'user__username']
    readonly_fields = ['id', 'user']
    
    fieldsets = (
        ('User', {
            'fields': ('id', 'user')
        }),
        ('Notification Preferences', {
            'fields': ('email_notifications', 'sms_notifications', 'push_notifications')
        }),
        ('Privacy Settings', {
            'fields': ('show_profile_publicly', 'show_email')
        }),
        ('Interests & Preferences', {
            'fields': ('interested_sports', 'preferred_time_slots', 'preferred_locations')
        }),
        ('Timestamps', {
            'fields': ('updated_at',)
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'


@admin.register(UserVerification)
class UserVerificationAdmin(admin.ModelAdmin):
    list_display = ['user_email', 'verification_type', 'is_verified', 'is_expired_display', 'created_at']
    list_filter = ['verification_type', 'is_verified', 'created_at']
    search_fields = ['user__email', 'token']
    readonly_fields = ['id', 'token', 'created_at', 'expires_at']
    
    fieldsets = (
        ('Verification Information', {
            'fields': ('id', 'user', 'verification_type', 'token')
        }),
        ('Status', {
            'fields': ('is_verified', 'verified_at', 'attempts', 'max_attempts')
        }),
        ('Timeline', {
            'fields': ('created_at', 'expires_at')
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    
    def is_expired_display(self, obj):
        return 'Yes' if obj.is_expired else 'No'
    is_expired_display.short_description = 'Expired?'


@admin.register(UserBookingStats)
class UserBookingStatsAdmin(admin.ModelAdmin):
    list_display = [
        'user_email', 'total_bookings', 'successful_bookings',
        'cancelled_bookings', 'get_success_rate'
    ]
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__email', 'user__username']
    readonly_fields = [
        'id', 'user', 'created_at', 'updated_at',
        'cancellation_rate', 'success_rate'
    ]
    
    fieldsets = (
        ('User', {
            'fields': ('id', 'user')
        }),
        ('Booking Statistics', {
            'fields': ('total_bookings', 'successful_bookings', 'cancelled_bookings', 'no_show_bookings')
        }),
        ('Financial Tracking', {
            'fields': ('total_amount_spent', 'total_refunded')
        }),
        ('Reviews & Ratings', {
            'fields': ('average_rating_given', 'total_reviews_given')
        }),
        ('Calculated Metrics', {
            'fields': ('success_rate', 'cancellation_rate')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    
    def get_success_rate(self, obj):
        return f"{obj.success_rate:.1f}%"
    get_success_rate.short_description = 'Success Rate'
