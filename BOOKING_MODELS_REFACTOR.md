# 📋 Booking Models Refactoring - Complete

## ✅ Status: COMPLETE

All booking models have been refactored to separate concerns and improve maintainability.

---

## 🔄 Changes Made

### 1. **NEW: BookingStatus Model** (Separate Status Table)

Centralized status management for both booking and refund statuses:

```python
class BookingStatus(models.Model):
    CATEGORY_CHOICES = [
        ('BOOKING', 'Booking Status'),
        ('REFUND', 'Refund Status'),
    ]
    
    id = UUIDField()
    name = CharField(unique=True)  # e.g., PENDING, CONFIRMED, PAID, etc.
    category = CharField(choices=CATEGORY_CHOICES)
    description = TextField()
    is_active = BooleanField()
    # DB table: bookings_status
```

**Statuses to create:**
- Booking: PENDING, CONFIRMED, PAYMENT_INITIATED, PAID, COMPLETED, NO_SHOW
- Refund: PENDING_REFUND, REFUND_INITIATED, REFUNDED, FAILED_REFUND

**Benefits:**
- ✅ Centralized status management
- ✅ Easy to add/modify statuses without migration
- ✅ Both booking and refund statuses in one table
- ✅ Indexed for fast queries

---

### 2. **MODIFIED: Booking Model**

Simplified and focused on booking information:

**Removed Fields:**
- ❌ `status` (CharField with choices) → Now FK to BookingStatus
- ❌ `cancellation_reason`
- ❌ `cancelled_at`
- ❌ `cancelled_by`
- ❌ `refund_status` (choices)
- ❌ `refund_amount`

**Added Fields:**
- ✅ `status` (FK to BookingStatus with category='BOOKING')
- ✅ `is_cancelled` (BooleanField, default=False)
- ✅ `facility` (FK to Facility - now explicit)

**Final Field Structure:**
```python
class Booking(models.Model):
    # Core relationships
    user = FK(User)
    facility = FK(Facility)
    selectedsport = FK(SportsAtFacility)
    
    # Booking details
    booking_reference = CharField(unique=True)
    date = DateField()
    start_time = TimeField()
    end_time = TimeField()
    
    # Status
    status = FK(BookingStatus, limit_choices_to={'category': 'BOOKING'})
    is_cancelled = BooleanField(default=False)
    
    # Pricing
    price_per_unit = DecimalField()
    quantity = IntegerField()
    base_amount = DecimalField()
    tax_amount = DecimalField()
    discount_amount = DecimalField()
    total_amount = DecimalField()
    transaction_id = CharField()
    
    # Participants
    number_of_participants = IntegerField()
    participant_names = JSONField()
    
    # Special requests
    special_requests = TextField()
    
    # Timestamps
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

**DB Table:** `bookings_booking`

---

### 3. **NEW: BookingCancellation Model** (Consolidate Cancellation Details)

Separate model to track all cancellation-related information:

```python
class BookingCancellation(models.Model):
    # One-to-one with Booking
    booking = OneToOneField(Booking, related_name='cancellation')
    
    # Cancellation details
    reason = TextField()
    cancelled_by = FK(User)
    cancelled_at = DateTimeField(auto_now_add=True)
    
    # Refund information
    refund_status = FK(BookingStatus, limit_choices_to={'category': 'REFUND'})
    refund_amount = DecimalField()
    refund_initiated_at = DateTimeField(null=True)
    refund_completed_at = DateTimeField(null=True)
    refund_transaction_id = CharField(null=True)
    
    # Timestamps
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

**Benefits:**
- ✅ Separates cancellation concerns from booking
- ✅ All refund tracking in one place
- ✅ Tracks refund lifecycle (initiated → completed)
- ✅ OneToOne ensures only one cancellation per booking
- ✅ Indexed for fast lookups

**DB Table:** `bookings_cancellation`

---

### 4. **UNCHANGED: Payment Model**

Payment model retains its own STATUS_CHOICES as it handles payment gateway states:
- INITIATED
- PROCESSING
- SUCCESS
- FAILED
- REFUNDED

---

## 📊 Model Relationships

```
BookingStatus (separate table)
├── 1:M → Booking (via status FK, category='BOOKING')
└── 1:M → BookingCancellation (via refund_status FK, category='REFUND')

Booking
├── FK → User
├── FK → Facility
├── FK → SportsAtFacility
├── FK → BookingStatus (booking status)
└── 1:1 → BookingCancellation (cancellation details)

BookingCancellation
├── OneToOne → Booking
├── FK → User (cancelled_by)
├── FK → BookingStatus (refund_status)
└── Track refund lifecycle

Payment
├── OneToOne → Booking
└── Own status management (payment gateway)
```

---

## 🔄 Data Migration Strategy

### For Existing Bookings with Cancellations:

```python
# After migrations run:
from bookings.models import Booking, BookingCancellation, BookingStatus

# Create refund statuses first
refund_status, _ = BookingStatus.objects.get_or_create(
    name='PENDING_REFUND',
    category='REFUND',
    description='Refund pending'
)

# Create refund completed status
refund_completed, _ = BookingStatus.objects.get_or_create(
    name='REFUNDED',
    category='REFUND',
    description='Refund completed'
)

# Migrate existing cancelled bookings
for booking in Booking.objects.filter(is_cancelled=True):
    BookingCancellation.objects.create(
        booking=booking,
        reason='Migrated from old model',
        cancelled_by=booking.user,
        refund_status=refund_status,  # or refund_completed
        refund_amount=booking.refund_amount or booking.total_amount,
        refund_completed_at=booking.cancelled_at if 'REFUNDED' in booking.status else None
    )
```

---

## 🛠️ Usage Examples

### Create Booking Status Records

```python
from bookings.models import BookingStatus

# Booking statuses
BookingStatus.objects.create(
    name='PENDING',
    category='BOOKING',
    description='Booking pending confirmation'
)
BookingStatus.objects.create(
    name='CONFIRMED',
    category='BOOKING',
    description='Booking confirmed'
)
BookingStatus.objects.create(
    name='PAID',
    category='BOOKING',
    description='Payment received'
)

# Refund statuses
BookingStatus.objects.create(
    name='PENDING_REFUND',
    category='REFUND',
    description='Refund pending initiation'
)
BookingStatus.objects.create(
    name='REFUND_INITIATED',
    category='REFUND',
    description='Refund initiated in gateway'
)
BookingStatus.objects.create(
    name='REFUNDED',
    category='REFUND',
    description='Refund completed'
)
BookingStatus.objects.create(
    name='FAILED_REFUND',
    category='REFUND',
    description='Refund failed'
)
```

### Create a Booking

```python
from bookings.models import Booking, BookingStatus

pending_status = BookingStatus.objects.get(name='PENDING', category='BOOKING')

booking = Booking.objects.create(
    user=user,
    facility=facility,
    selectedsport=sports_at_facility,
    booking_reference='AUTO_GENERATED',
    date='2026-04-15',
    start_time='10:00:00',
    end_time='11:00:00',
    status=pending_status,
    is_cancelled=False,
    price_per_unit=Decimal('500.00'),
    quantity=1,
    base_amount=Decimal('500.00'),
    total_amount=Decimal('500.00'),
    number_of_participants=4
)
```

### Cancel a Booking with Refund

```python
from bookings.models import BookingCancellation, BookingStatus
from django.utils import timezone

# Get statuses
refund_pending = BookingStatus.objects.get(name='PENDING_REFUND', category='REFUND')

# Create cancellation record
cancellation = BookingCancellation.objects.create(
    booking=booking,
    reason='User requested cancellation',
    cancelled_by=user,
    refund_status=refund_pending,
    refund_amount=booking.total_amount
)

# Mark booking as cancelled
booking.is_cancelled = True
booking.save()
```

### Update Refund Status

```python
refund_completed = BookingStatus.objects.get(name='REFUNDED', category='REFUND')

cancellation = booking.cancellation
cancellation.refund_status = refund_completed
cancellation.refund_initiated_at = timezone.now()
cancellation.refund_completed_at = timezone.now()
cancellation.refund_transaction_id = 'TXN_123456'
cancellation.save()
```

### Query Examples

```python
# Get all pending bookings
pending = BookingStatus.objects.get(name='PENDING', category='BOOKING')
pending_bookings = Booking.objects.filter(status=pending)

# Get all cancelled bookings with refund status
Booking.objects.filter(is_cancelled=True).select_related('cancellation__refund_status')

# Get refunds pending completion
from django.utils import timezone
from datetime import timedelta
pending_refund = BookingStatus.objects.get(name='PENDING_REFUND', category='REFUND')
BookingCancellation.objects.filter(
    refund_status=pending_refund,
    cancelled_at__lt=timezone.now() - timedelta(days=1)
)

# Get bookings by sport
bookings_by_sport = Booking.objects.filter(
    selectedsport__sport_type__name='Tennis'
).select_related('user', 'facility', 'status')
```

---

## 🗄️ Database Schema

### bookings_status
```
id (UUID, PK)
name (VARCHAR, UNIQUE)
category (VARCHAR)
description (TEXT)
is_active (BOOLEAN)
created_at (DATETIME)
updated_at (DATETIME)

UNIQUE: (name, category)
INDEXES: name, category, is_active
```

### bookings_booking
```
id (UUID, PK)
user_id (FK)
facility_id (FK)
selectedsport_id (FK)
booking_reference (VARCHAR, UNIQUE)
date (DATE)
start_time (TIME)
end_time (TIME)
status_id (FK → bookings_status)
is_cancelled (BOOLEAN)
price_per_unit (DECIMAL)
quantity (INT)
base_amount (DECIMAL)
tax_amount (DECIMAL)
discount_amount (DECIMAL)
total_amount (DECIMAL)
transaction_id (VARCHAR)
number_of_participants (INT)
participant_names (JSON)
special_requests (TEXT)
created_at (DATETIME)
updated_at (DATETIME)

INDEXES: [user,status], facility, status, start_time, created_at
```

### bookings_cancellation
```
id (UUID, PK)
booking_id (OneToOne FK)
reason (TEXT)
cancelled_by_id (FK → users)
cancelled_at (DATETIME)
refund_status_id (FK → bookings_status)
refund_amount (DECIMAL)
refund_initiated_at (DATETIME, NULL)
refund_completed_at (DATETIME, NULL)
refund_transaction_id (VARCHAR, NULL)
created_at (DATETIME)
updated_at (DATETIME)

INDEXES: booking, refund_status, cancelled_at
```

---

## 🚀 Migration Commands

```bash
# 1. Create migrations
python manage.py makemigrations bookings

# 2. Review migrations
cat bookings/migrations/0xxx_*.py

# 3. Create BookingStatus records (important!)
python manage.py shell
# Run the setup code above

# 4. Apply migrations
python manage.py migrate bookings

# 5. Update admin and serializers
# See admin.py and serializers.py updates
```

---

## ⚠️ Important Notes

1. **No facility FK in old booking model** - I added explicit `facility` FK (was implicit via related name)
2. **Status now required** - `status` is FK to BookingStatus (required, no default)
3. **Cancellation is optional** - `BookingCancellation` created only when booking is cancelled
4. **is_cancelled flag** - Quick way to check if booking is cancelled without querying related object
5. **OneToOne relationship** - Only one cancellation per booking

---

## 📋 Checklist

- [x] Created BookingStatus model
- [x] Modified Booking model (removed cancellation fields)
- [x] Added is_cancelled to Booking
- [x] Created BookingCancellation model
- [x] Updated imports and references
- [ ] Create migrations
- [ ] Set up initial BookingStatus records
- [ ] Run migrations
- [ ] Update admin.py
- [ ] Update serializers (if using DRF)
- [ ] Update API views to use new models
- [ ] Test queries and API endpoints
- [ ] Data migration for existing cancelled bookings

---

## 📞 Related Files Modified

- `bookings/models.py` - Main changes
- References to update:
  - `bookings/admin.py` - Add BookingStatus, update Booking, add BookingCancellation
  - `bookings/serializers.py` - Update status serialization
  - `bookings/views.py` - Update cancellation logic

---

**Migration Status:** Ready for `makemigrations` ✅
