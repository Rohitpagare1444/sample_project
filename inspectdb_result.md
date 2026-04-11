# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150)

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group', 'permission'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255)
    codename = models.CharField(max_length=100)
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type', 'codename'),)


class Booking(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    booking_reference = models.CharField(unique=True, max_length=20)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_cancelled = models.IntegerField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    base_amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    number_of_participants = models.IntegerField()
    participant_names = models.JSONField()
    special_requests = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING, blank=True, null=True)
    selectedsport = models.ForeignKey('FacilitiesAvailableSportsAtFacility', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey('Users', models.DO_NOTHING, blank=True, null=True)
    status = models.ForeignKey('BookingStatuses', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'booking'


class BookingStatuses(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    name = models.CharField(unique=True, max_length=50)
    category = models.CharField(max_length=20)
    description = models.TextField(blank=True, null=True)
    is_active = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'booking_statuses'
        unique_together = (('name', 'category'),)


class BookingsCancellation(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    reason = models.TextField()
    cancelled_at = models.DateTimeField()
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2)
    refund_initiated_at = models.DateTimeField(blank=True, null=True)
    refund_completed_at = models.DateTimeField(blank=True, null=True)
    refund_transaction_id = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    booking = models.OneToOneField(Booking, models.DO_NOTHING, blank=True, null=True)
    cancelled_by = models.ForeignKey('Users', models.DO_NOTHING, blank=True, null=True)
    refund_status = models.ForeignKey(BookingStatuses, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'bookings_cancellation'


class BookingsPayment(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    payment_method = models.CharField(max_length=20)
    status = models.CharField(max_length=20)
    gateway_transaction_id = models.CharField(unique=True, max_length=255, blank=True, null=True)
    gateway_response = models.JSONField(blank=True, null=True)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3)
    platform_fee = models.DecimalField(max_digits=10, decimal_places=2)
    convenience_fee = models.DecimalField(max_digits=10, decimal_places=2)
    initiated_at = models.DateTimeField()
    completed_at = models.DateTimeField(blank=True, null=True)
    failed_at = models.DateTimeField(blank=True, null=True)
    failure_reason = models.TextField(blank=True, null=True)
    idempotency_key = models.CharField(unique=True, max_length=255, blank=True, null=True)
    booking = models.OneToOneField(Booking, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'bookings_payment'


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(blank=True, null=True)
    object_repr = models.CharField(max_length=200)
    action_flag = models.PositiveSmallIntegerField()
    change_message = models.TextField()
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey('Users', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100)
    model = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40)
    session_data = models.TextField()
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'


class FacilitiesAmenity(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    image = models.CharField(max_length=100, blank=True, null=True)
    is_available = models.IntegerField()
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'facilities_amenity'
        unique_together = (('facility', 'name'),)


class FacilitiesAvailableSportsAtFacility(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    start_time = models.TimeField()
    close_time = models.TimeField()
    available_fields = models.IntegerField()
    slot_duration = models.CharField(max_length=20)
    price_per_session = models.DecimalField(max_digits=10, decimal_places=2)
    total_rating = models.FloatField()
    total_sport_reviews = models.IntegerField()
    is_active = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING)
    sport_type = models.ForeignKey('FacilitiesSportType', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'facilities_available_sports_at_facility'
        unique_together = (('facility', 'sport_type'),)


class FacilitiesDocument(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    document = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_verified = models.IntegerField()
    uploaded_at = models.DateTimeField()
    verified_at = models.DateTimeField(blank=True, null=True)
    document_type = models.ForeignKey('FacilitiesDocumentType', models.DO_NOTHING)
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING)
    verified_by = models.ForeignKey('Users', models.DO_NOTHING, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'facilities_document'


class FacilitiesDocumentType(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(unique=True, max_length=50)
    display_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_required = models.IntegerField()
    is_active = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'facilities_document_type'


class FacilitiesImage(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    image = models.CharField(max_length=100)
    caption = models.CharField(max_length=255, blank=True, null=True)
    is_primary = models.IntegerField()
    uploaded_at = models.DateTimeField()
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'facilities_image'


class FacilitiesSportType(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(unique=True, max_length=100)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'facilities_sport_type'


class FacilitiesTimeslot(models.Model):
    id = models.BigAutoField(primary_key=True)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING)
    sports_at_facility = models.ForeignKey(FacilitiesAvailableSportsAtFacility, models.DO_NOTHING)
    status = models.ForeignKey('FacilitiesTimeslotStatus', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'facilities_timeslot'
        unique_together = (('facility', 'sports_at_facility', 'date', 'start_time', 'end_time'),)


class FacilitiesTimeslotStatus(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(unique=True, max_length=50)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'facilities_timeslot_status'


class ReviewsFacilityReview(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    rating = models.IntegerField()
    review_text = models.TextField()
    helpful_count = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    booking = models.ForeignKey(Booking, models.DO_NOTHING, blank=True, null=True)
    facility = models.ForeignKey('SportsFacility', models.DO_NOTHING)
    reviewer = models.ForeignKey('Users', models.DO_NOTHING, blank=True, null=True)
    sport_type = models.ForeignKey(FacilitiesSportType, models.DO_NOTHING, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'reviews_facility_review'


class SportsFacility(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    name = models.CharField(max_length=255)
    description = models.TextField()
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    latitude = models.FloatField()
    longitude = models.FloatField()
    location_link = models.CharField(max_length=500, blank=True, null=True)
    avg_pricing = models.DecimalField(max_digits=10, decimal_places=2)
    total_ratings = models.FloatField()
    total_reviews = models.IntegerField()
    total_bookings = models.IntegerField()
    status = models.CharField(max_length=20)
    is_verified = models.IntegerField()
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    max_advance_booking_days = models.IntegerField()
    contact_phone1 = models.CharField(max_length=20)
    contact_phone2 = models.CharField(max_length=20, blank=True, null=True)
    contact_email = models.CharField(max_length=254)
    max_concurrent_bookings = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    owner = models.ForeignKey('Users', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'sports_facility'


class UserBookingStats(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    total_bookings = models.IntegerField()
    successful_bookings = models.IntegerField()
    cancelled_bookings = models.IntegerField()
    no_show_bookings = models.IntegerField()
    total_refunded = models.DecimalField(max_digits=15, decimal_places=2)
    total_reviews_given = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    user = models.OneToOneField('Users', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'user_booking_stats'


class Users(models.Model):
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.IntegerField()
    username = models.CharField(unique=True, max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    is_staff = models.IntegerField()
    date_joined = models.DateTimeField()
    id = models.CharField(primary_key=True, max_length=32)
    email = models.CharField(unique=True, max_length=50)
    phone_number = models.CharField(unique=True, max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    profile_image = models.CharField(max_length=100, blank=True, null=True)
    last_login_ip = models.CharField(max_length=39, blank=True, null=True)
    last_login_device = models.CharField(max_length=255, blank=True, null=True)
    login_attempts = models.IntegerField()
    locked_until = models.DateTimeField(blank=True, null=True)
    is_active = models.IntegerField()
    is_email_verified = models.IntegerField()
    is_phone_verified = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    last_password_changed = models.DateTimeField(blank=True, null=True)
    role = models.ForeignKey('UsersRole', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'users'


class UsersGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(Users, models.DO_NOTHING)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'users_groups'
        unique_together = (('user', 'group'),)


class UsersPreferences(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    email_notifications = models.IntegerField()
    sms_notifications = models.IntegerField()
    push_notifications = models.IntegerField()
    interested_sports = models.JSONField()
    preferred_locations = models.JSONField()
    updated_at = models.DateTimeField()
    user = models.OneToOneField(Users, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'users_preferences'


class UsersRole(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(unique=True, max_length=50)
    description = models.TextField(blank=True, null=True)
    permissions = models.JSONField()
    is_active = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'users_role'


class UsersUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(Users, models.DO_NOTHING)
    permission = models.ForeignKey(AuthPermission, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'users_user_permissions'
        unique_together = (('user', 'permission'),)


class UsersVerification(models.Model):
    id = models.CharField(primary_key=True, max_length=32)
    verification_type = models.CharField(max_length=10)
    token = models.CharField(unique=True, max_length=255)
    is_verified = models.IntegerField()
    otp_secret = models.CharField(max_length=32, blank=True, null=True)
    otp_enabled = models.IntegerField()
    verified_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    attempts = models.IntegerField()
    max_attempts = models.IntegerField()
    user = models.ForeignKey(Users, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'users_verification'