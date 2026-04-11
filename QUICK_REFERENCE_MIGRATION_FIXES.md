# 🚨 Quick Reference: Lines That Will Fail Migrations

## File-by-File Breakdown

---

## ❌ facilities/models.py

### Line 4 - CRITICAL: Circular Import
```python
from bookings.models import Booking  # ❌ WILL FAIL
```

**Fix:**
- Remove this import
- Use string reference in ForeignKey: `'bookings.Booking'`

**Current issue:** bookings.models imports FacilityTimeSlot from facilities, creating circular dependency

---

### Line 39 - MEDIUM Priority: Unconventional Through Model Reference
```python
sports_types = models.ManyToManyField(SportType, through="sports_at_facility", ...)  # ⚠️ Should be "SportsAtFacility"
```

**Status:** Will work but violates conventions
**Recommendation:** Change to `through="SportsAtFacility"` (CamelCase)

---

### Line 272 - CRITICAL + MEDIUM: Circular FK + Missing Spaces
```python
booking=models.ForeignKey(Booking,on_delete=models.SET_NULL,related_name="reviews_for_booking",null=True)
# ❌ No space around = and missing spaces after commas
```

**Fixes:**
1. Change `Booking` to `'bookings.Booking'` (string reference)
2. Add proper spacing (PEP 8)

**Corrected version:**
```python
booking = models.ForeignKey(
    'bookings.Booking',
    on_delete=models.SET_NULL,
    related_name="reviews_for_booking",
    null=True
)
```

---

### Line 278 - MEDIUM Priority: Dangerous ON_DELETE=CASCADE
```python
sport_type = models.ForeignKey(
    SportType,
    on_delete=models.CASCADE,  # ⚠️ Will delete all reviews when sport is deleted
    ...
)
```

**Issue:** If a sport type is deleted, all reviews for that sport are deleted

**Better approach:**
```python
sport_type = models.ForeignKey(
    SportType,
    on_delete=models.SET_NULL,
    ...
)
```

---

### Line 338 - CRITICAL: Missing FacilityTimeSlotStatus Records
```python
status = models.ForeignKey(
    FacilityTimeSlotStatus,
    on_delete=models.PROTECT,  # ❌ WILL FAIL - No records exist
    ...
)
```

**Must create before any time slots:** AVAILABLE, BOOKED, RESERVED, MAINTENANCE, UNAVAILABLE

---

## ❌ bookings/models.py

### Line 42 - CRITICAL: Missing BookingStatus Records (BOOKING category)
```python
status = models.ForeignKey(
    BookingStatus,
    on_delete=models.PROTECT,
    limit_choices_to={'category': 'BOOKING'},  # ❌ WILL FAIL - No records exist
)
```

**Must create:** PENDING, CONFIRMED, PAID, COMPLETED, NO_SHOW

---

### Line 40 - MEDIUM Priority: ON_DELETE=CASCADE for Facility
```python
facility = models.ForeignKey(Facility, on_delete=models.CASCADE, ...)  # ⚠️ Deletes all bookings when facility deleted
```

**Consider using SET_NULL instead:**
```python
facility = models.ForeignKey(
    Facility,
    on_delete=models.SET_NULL,
    null=True,
    ...
)
```

---

### Line 155 - CRITICAL: Missing BookingStatus Records (REFUND category)
```python
refund_status = models.ForeignKey(
    BookingStatus,
    on_delete=models.PROTECT,
    limit_choices_to={'category': 'REFUND'},  # ❌ WILL FAIL - No records exist
)
```

**Must create:** PENDING_REFUND, REFUND_INITIATED, REFUNDED, FAILED_REFUND

---

### Line 212 - HIGH Priority: Unique Constraint Without NULL
```python
gateway_transaction_id = models.CharField(max_length=255, unique=True)  # ⚠️ Unique without null=True can fail
```

**Better approach:**
```python
gateway_transaction_id = models.CharField(
    max_length=255,
    unique=True,
    null=True,
    blank=True
)
```

---

### Line 232 - HIGH Priority: Unique Constraint Without NULL
```python
idempotency_key = models.CharField(max_length=255, unique=True)  # ⚠️ Same issue
```

**Better approach:**
```python
idempotency_key = models.CharField(
    max_length=255,
    unique=True,
    null=True,
    blank=True
)
```

---

## ❌ users/models.py

### Line 33 - CRITICAL: Missing Role Records
```python
role = models.ForeignKey(Role, on_delete=models.PROTECT, ...)  # ❌ WILL FAIL - No Role records exist
```

**Must create before any users:** ADMIN, FACILITY_OWNER, USER

---

## 📝 POST-MIGRATION SETUP SCRIPT

After running `python manage.py migrate`, run this in Django shell:

```bash
python manage.py shell
```

```python
# 1. Create Roles
from users.models import Role

roles_data = [
    {'name': 'ADMIN', 'description': 'Administrator', 'permissions': ['all']},
    {'name': 'FACILITY_OWNER', 'description': 'Facility Owner', 'permissions': ['manage_facility', 'view_bookings']},
    {'name': 'USER', 'description': 'Regular User', 'permissions': ['book_slots', 'give_reviews']},
]

for role_data in roles_data:
    Role.objects.create(**role_data)

print("✅ Roles created")

# 2. Create BookingStatus (BOOKING category)
from bookings.models import BookingStatus

booking_statuses = [
    {'name': 'PENDING', 'category': 'BOOKING', 'description': 'Booking pending confirmation'},
    {'name': 'CONFIRMED', 'category': 'BOOKING', 'description': 'Booking confirmed'},
    {'name': 'PAID', 'category': 'BOOKING', 'description': 'Payment received'},
    {'name': 'COMPLETED', 'category': 'BOOKING', 'description': 'Booking completed'},
    {'name': 'NO_SHOW', 'category': 'BOOKING', 'description': 'User did not show up'},
]

for status_data in booking_statuses:
    BookingStatus.objects.create(**status_data)

print("✅ Booking statuses (BOOKING) created")

# 3. Create BookingStatus (REFUND category)
refund_statuses = [
    {'name': 'PENDING_REFUND', 'category': 'REFUND', 'description': 'Refund pending'},
    {'name': 'REFUND_INITIATED', 'category': 'REFUND', 'description': 'Refund initiated with gateway'},
    {'name': 'REFUNDED', 'category': 'REFUND', 'description': 'Refund completed successfully'},
    {'name': 'FAILED_REFUND', 'category': 'REFUND', 'description': 'Refund failed'},
]

for status_data in refund_statuses:
    BookingStatus.objects.create(**status_data)

print("✅ Booking statuses (REFUND) created")

# 4. Create FacilityTimeSlotStatus
from facilities.models import FacilityTimeSlotStatus

slot_statuses = [
    {'name': 'AVAILABLE', 'description': 'Time slot is available for booking'},
    {'name': 'BOOKED', 'description': 'Time slot is booked'},
    {'name': 'RESERVED', 'description': 'Time slot is reserved'},
    {'name': 'MAINTENANCE', 'description': 'Facility under maintenance'},
    {'name': 'UNAVAILABLE', 'description': 'Slot unavailable'},
]

for status_data in slot_statuses:
    FacilityTimeSlotStatus.objects.create(**status_data)

print("✅ Facility time slot statuses created")

# 5. Verify all records created
print("\n📊 Verification:")
print(f"  - Roles: {Role.objects.count()} (expected: 3)")
print(f"  - BookingStatus (BOOKING): {BookingStatus.objects.filter(category='BOOKING').count()} (expected: 5)")
print(f"  - BookingStatus (REFUND): {BookingStatus.objects.filter(category='REFUND').count()} (expected: 4)")
print(f"  - FacilityTimeSlotStatus: {FacilityTimeSlotStatus.objects.count()} (expected: 5)")
print("\n✅ All required records created successfully!")
```

---

## 🔧 Fixes to Apply BEFORE Running `makemigrations`

### Priority 1 - Apply Immediately (Required)

**File: facilities/models.py**

**Change Line 4:**
```python
# FROM:
from bookings.models import Booking

# TO:
# Remove this line - use string reference in ForeignKey instead
```

**Change Line 272:**
```python
# FROM:
booking=models.ForeignKey(Booking,on_delete=models.SET_NULL,related_name="reviews_for_booking",null=True)

# TO:
booking = models.ForeignKey(
    'bookings.Booking',
    on_delete=models.SET_NULL,
    related_name="reviews_for_booking",
    null=True
)
```

**Change Line 39 (Optional but recommended):**
```python
# FROM:
sports_types = models.ManyToManyField(SportType, through="sports_at_facility", related_name='facilities')

# TO:
sports_types = models.ManyToManyField(SportType, through="SportsAtFacility", related_name='facilities')
```

---

### Priority 2 - Apply for Better Design

**File: bookings/models.py**

**Change Line 40 (Optional):**
```python
# FROM:
facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='bookings')

# TO:
facility = models.ForeignKey(
    Facility,
    on_delete=models.SET_NULL,
    null=True,
    related_name='bookings'
)
```

---

**File: facilities/models.py**

**Change Line 278 (Optional):**
```python
# FROM:
sport_type = models.ForeignKey(SportType, on_delete=models.CASCADE, ...)

# TO:
sport_type = models.ForeignKey(SportType, on_delete=models.SET_NULL, ...)
```

---

## ✅ Migration Execution Steps

```bash
# Step 1: Apply critical fixes (see above)
# Step 2: Make migrations
python manage.py makemigrations

# Step 3: Run migrations
python manage.py migrate

# Step 4: Create required records (run the shell script above)
python manage.py shell < create_initial_data.py

# Step 5: Verify
python manage.py check
```

---

## 🎯 Expected Warnings

After `makemigrations`, you may see:

```
? The field 'Booking.facility' was added with a default of None inside a model
  (models.Booking). This breaks data consistency!
```

**Response:** This is expected. The field is either:
- New table (no existing data)
- Already has null=True (allows NULL)
- Has a default value

---

## 📊 Lines Summary

| File | Line | Issue | Severity |
|------|------|-------|----------|
| facilities/models.py | 4 | Circular import | 🔴 CRITICAL |
| facilities/models.py | 39 | Unconventional through ref | 🟡 MEDIUM |
| facilities/models.py | 272 | Circular FK + spacing | 🔴 CRITICAL + 🟡 MEDIUM |
| facilities/models.py | 278 | CASCADE deletes reviews | 🟡 MEDIUM |
| facilities/models.py | 338 | Missing status records | 🔴 CRITICAL |
| bookings/models.py | 40 | CASCADE deletes bookings | 🟡 MEDIUM |
| bookings/models.py | 42 | Missing status records | 🔴 CRITICAL |
| bookings/models.py | 155 | Missing status records | 🔴 CRITICAL |
| bookings/models.py | 212 | Unique without null | 🟠 HIGH |
| bookings/models.py | 232 | Unique without null | 🟠 HIGH |
| users/models.py | 33 | Missing role records | 🔴 CRITICAL |

**Total Issues:** 11 key issues  
**Critical Fixes Needed:** 5  
**Post-Migration Setup:** Required for 3 models
