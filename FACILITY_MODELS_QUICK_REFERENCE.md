# 🚀 Quick Reference - Modified Models

## Model Modifications Summary

### 1. **SportsAtFacility** (NEW - Through Table)
Multi-sport support with independent configuration per sport:

```python
# Create
SportsAtFacility.objects.create(
    facility=facility,
    sport_type=sport,
    start_time='06:00',
    close_time='22:00',
    available_fields=3,           # Number of courts/fields
    slot_duration='HOURLY',       # or 'HALF_HOURLY'
    price_per_session=500,        # ₹ per session
)

# Query
facility.sports.all()
facility.sports.get(sport_type__name='Tennis')
```

**Fields Included:**
- `facility` (FK)
- `sport_type` (FK)
- `start_time` & `close_time` (sport-specific hours)
- `available_fields` (number of courts)
- `slot_duration` (HOURLY or HALF_HOURLY)
- `price_per_session` (per-sport pricing)
- `total_rating` & `total_sport_reviews` (sport-specific ratings)
- `average_sport_rating()` method

---

### 2. **FacilityAmenity** (ENHANCED)
Added visual representation:

```python
# NEW FIELD
image = ImageField(upload_to='amenity_images/', blank=True, null=True)

# Example
amenity.image.url  # Access image
```

---

### 3. **FacilityDocument** (NEW)
Verification document management:

```python
# Create
FacilityDocument.objects.create(
    facility=facility,
    document_type='BUSINESS_LICENSE',  # or REGISTRATION, INSURANCE, TAX_ID, etc.
    document=file,
    description="Business License",
    is_verified=False,  # Admin to verify
)

# Admin verification
doc.is_verified = True
doc.verified_by = admin_user
doc.verified_at = timezone.now()
doc.save()

# Query by status
docs = facility.documents.filter(is_verified=True)
```

**Document Types:**
- BUSINESS_LICENSE
- REGISTRATION_CERTIFICATE
- INSURANCE
- TAX_ID
- OWNERSHIP_PROOF
- SAFETY_COMPLIANCE
- OTHER

---

### 4. **FacilityReview** (ENHANCED)
Sport-category specific reviews:

```python
# Create
FacilityReview.objects.create(
    facility=facility,
    sport_type=tennis,        # NEW: Which sport
    reviewer=user,
    rating=5,
    title="Best Tennis Courts!"
)

# Query by sport
tennis_reviews = FacilityReview.objects.filter(
    facility=facility,
    sport_type__name='Tennis'
)

# Get sport-specific average
avg = tennis_reviews.aggregate(
    Avg('rating')
)['rating__avg']
```

**Key Constraint:** `unique_together = ['facility', 'sport_type', 'reviewer']`
- One review per user per sport per facility

---

## Real-World Example

```python
from facilities.models import (
    Facility, SportType, SportsAtFacility, 
    FacilityAmenity, FacilityDocument, FacilityReview
)
from decimal import Decimal
from datetime import time

# Get or create sports
tennis = SportType.objects.get(name='Tennis')
badminton = SportType.objects.get(name='Badminton')

# Get facility
facility = Facility.objects.get(name='Premier Sports Complex')

# Configure Sports with different timings and pricing
SportsAtFacility.objects.bulk_create([
    SportsAtFacility(
        facility=facility,
        sport_type=tennis,
        start_time=time(6, 0),
        close_time=time(22, 0),
        available_fields=3,
        slot_duration='HOURLY',
        price_per_session=Decimal('500.00'),
    ),
    SportsAtFacility(
        facility=facility,
        sport_type=badminton,
        start_time=time(7, 0),
        close_time=time(21, 0),
        available_fields=4,
        slot_duration='HALF_HOURLY',
        price_per_session=Decimal('300.00'),
    ),
])

# Add amenity with image
parking = FacilityAmenity.objects.create(
    facility=facility,
    name='Parking',
    image='parking.jpg'  # Upload from request.FILES
)

# Upload verification documents
FacilityDocument.objects.create(
    facility=facility,
    document_type='BUSINESS_LICENSE',
    document='license.pdf'
)

# User leaves sport-specific reviews
FacilityReview.objects.create(
    facility=facility,
    sport_type=tennis,
    reviewer=user,
    rating=5,
    title="Great Tennis Courts!"
)

FacilityReview.objects.create(
    facility=facility,
    sport_type=badminton,
    reviewer=user,
    rating=4,
    title="Good Badminton Facility"
)

# Query data
print(f"Tennis Rating: {facility.sports.get(sport_type=tennis).average_sport_rating()}★")
print(f"Available Tennis Courts: {facility.sports.get(sport_type=tennis).available_fields}")
print(f"Badminton Price: ₹{facility.sports.get(sport_type=badminton).price_per_session}")
```

---

## Migration Steps

```bash
# 1. Create migrations
python manage.py makemigrations facilities

# 2. Review migrations (check the migration file)
cat facilities/migrations/0xxx_*.py

# 3. Apply migrations
python manage.py migrate facilities

# 4. Test in shell
python manage.py shell
>>> from facilities.models import SportsAtFacility
>>> SportsAtFacility.objects.all()
```

---

## Performance Optimizations

All new fields are **indexed** for fast queries:

```python
# Fast queries (indexed)
Facility.objects.filter(sports__sport_type__name='Tennis')
FacilityDocument.objects.filter(is_verified=True)
FacilityReview.objects.filter(facility=facility, sport_type=tennis)
```

---

## Related Serializer Changes (DRF)

If using Django REST Framework, you'll need to update serializers:

```python
# Example for FacilityReview
class FacilityReviewSerializer(serializers.ModelSerializer):
    sport_type = SportTypeSerializer(read_only=True)
    sport_type_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=SportType.objects.all()
    )
    
    class Meta:
        model = FacilityReview
        fields = ['id', 'facility', 'sport_type', 'sport_type_id', 'rating', ...]
```

---

## Admin Registration (Django Admin)

```python
# facilities/admin.py

from django.contrib import admin
from .models import SportsAtFacility, FacilityDocument, FacilityReview, FacilityAmenity

@admin.register(SportsAtFacility)
class SportsAtFacilityAdmin(admin.ModelAdmin):
    list_display = ['facility', 'sport_type', 'available_fields', 'slot_duration', 'price_per_session']
    list_filter = ['facility', 'sport_type', 'slot_duration']
    search_fields = ['facility__name']

@admin.register(FacilityDocument)
class FacilityDocumentAdmin(admin.ModelAdmin):
    list_display = ['facility', 'document_type', 'is_verified', 'uploaded_at']
    list_filter = ['document_type', 'is_verified']
    actions = ['mark_as_verified']
    
    def mark_as_verified(self, request, queryset):
        queryset.update(is_verified=True, verified_by=request.user)
    
@admin.register(FacilityReview)
class FacilityReviewAdmin(admin.ModelAdmin):
    list_display = ['facility', 'sport_type', 'reviewer', 'rating', 'created_at']
    list_filter = ['sport_type', 'rating']
    search_fields = ['facility__name', 'reviewer__username']
```

---

## Summary of Changes

| Model | Type | Changes |
|-------|------|---------|
| **SportsAtFacility** | NEW | Complete through table with 9 fields |
| **FacilityAmenity** | ENHANCED | +1 field (image) |
| **FacilityDocument** | NEW | Complete model with 7 fields |
| **FacilityReview** | ENHANCED | +1 FK (sport_type), updated unique constraint |

**Total New Fields:** 17+  
**New Indexes:** 7  
**Backward Compatible:** ✅ Yes (data migration may be needed for reviews)

---

## Need Help?

Refer to: [FACILITY_MODELS_CHANGES.md](FACILITY_MODELS_CHANGES.md) for detailed documentation
