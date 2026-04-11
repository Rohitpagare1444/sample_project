# Django Migration Exceptions Analysis

**Created:** April 7, 2026  
**Purpose:** Identify lines in models.py files that could raise exceptions during migrations

---

## 🔴 CRITICAL ISSUES (Will Fail Migrations)

### 1. **CIRCULAR IMPORT DEPENDENCY**
**File:** `facilities/models.py` - Line 4  
**Severity:** 🔴 CRITICAL  
**Code:**
```python
from bookings.models import Booking
```

**Problem:**
- `bookings/models.py` imports `FacilityTimeSlot` and `SportsAtFacility` from `facilities/models.py` (Line 2-3)
- `facilities/models.py` imports `Booking` from `bookings/models.py` (Line 4)
- **Circular dependency will cause ImportError during migration**

**Exception Type:** `ImportError: cannot import name 'Booking'`

**Solution:** Use string reference in ForeignKey instead of importing:
```python
# Remove: from bookings.models import Booking
# Change: booking=models.ForeignKey(Booking,...)
# To: booking=models.ForeignKey('bookings.Booking',...)
```

---

### 2. **MISSING REQUIRED FOREIGN KEY REFERENCES - BookingStatus**
**File:** `bookings/models.py` - Line 42  
**Severity:** 🔴 CRITICAL  
**Code:**
```python
status = models.ForeignKey(
    BookingStatus,
    on_delete=models.PROTECT,
    limit_choices_to={'category': 'BOOKING'},
)
```

**Problem:**
- `on_delete=PROTECT` prevents deletion of BookingStatus if records reference it
- **No BookingStatus records exist in DB when migration completes**
- Creating any Booking will fail with: `IntegrityError: FOREIGN KEY constraint failed`
- The limit_choices_to filter requires specific status to exist

**Exception Type:** `django.db.IntegrityError` or `django.core.exceptions.ValidationError`

**Solution:** Create BookingStatus records BEFORE creating Bookings:
```bash
# After migration, run:
python manage.py shell
>>> from bookings.models import BookingStatus
>>> BookingStatus.objects.create(name='PENDING', category='BOOKING', description='Booking pending confirmation')
>>> BookingStatus.objects.create(name='CONFIRMED', category='BOOKING', description='Booking confirmed')
>>> BookingStatus.objects.create(name='PAID', category='BOOKING', description='Payment received')
>>> BookingStatus.objects.create(name='COMPLETED', category='BOOKING', description='Booking completed')
>>> BookingStatus.objects.create(name='NO_SHOW', category='BOOKING', description='User did not show up')
```

---

### 3. **MISSING REQUIRED FOREIGN KEY REFERENCES - FacilityTimeSlotStatus**
**File:** `facilities/models.py` - Line 338  
**Severity:** 🔴 CRITICAL  
**Code:**
```python
status = models.ForeignKey(
    FacilityTimeSlotStatus,
    on_delete=models.PROTECT,
    help_text="Current status of this time slot"
)
```

**Problem:**
- `on_delete=PROTECT` prevents deletion of FacilityTimeSlotStatus
- **No FacilityTimeSlotStatus records exist when migration completes**
- Creating any FacilityTimeSlot will fail

**Exception Type:** `django.db.IntegrityError`

**Solution:** Create FacilityTimeSlotStatus records BEFORE creating FacilityTimeSlot records:
```bash
python manage.py shell
>>> from facilities.models import FacilityTimeSlotStatus
>>> FacilityTimeSlotStatus.objects.create(name='AVAILABLE', description='Time slot is available for booking')
>>> FacilityTimeSlotStatus.objects.create(name='BOOKED', description='Time slot is booked')
>>> FacilityTimeSlotStatus.objects.create(name='RESERVED', description='Time slot is reserved')
>>> FacilityTimeSlotStatus.objects.create(name='MAINTENANCE', description='Facility under maintenance')
>>> FacilityTimeSlotStatus.objects.create(name='UNAVAILABLE', description='Slot unavailable')
```

---

### 4. **MISSING REQUIRED FOREIGN KEY REFERENCES - Role**
**File:** `users/models.py` - Line 33 
**Severity:** 🔴 CRITICAL
**Code:**
```python
role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='users')
```

**Problem:**
- User.role is required (no null=True)
- `on_delete=PROTECT` prevents Role deletion
- **No Role records exist when User migration completes**
- Creating any User will fail since FK has no default

**Exception Type:** `django.db.IntegrityError` or `django.core.exceptions.ValidationError`

**Solution:** Create Role records BEFORE creating Users:
```bash
python manage.py shell
>>> from users.models import Role
>>> Role.objects.create(name='ADMIN', description='Administrator', permissions=['all'])
>>> Role.objects.create(name='FACILITY_OWNER', description='Facility Owner', permissions=['manage_facility', 'view_bookings'])
>>> Role.objects.create(name='USER', description='Regular User', permissions=['book_slots', 'give_reviews'])
```

---

## 🟠 HIGH PRIORITY ISSUES (Will Cause Runtime Errors)

### 5. **MISSING REQUIRED FOREIGN KEY REFERENCES - BookingCancellation.refund_status**
**File:** `bookings/models.py` - Line 155  
**Severity:** 🟠 HIGH  
**Code:**
```python
refund_status = models.ForeignKey(
    BookingStatus,
    on_delete=models.PROTECT,
    limit_choices_to={'category': 'REFUND'},
)
```

**Problem:**
- Required field (no null=True)
- Requires BookingStatus records with category='REFUND'
- Creating BookingCancellation will fail if refund_status doesn't exist

**Exception Type:** `django.db.IntegrityError`

**Solution:** Create REFUND category BookingStatus records:
```bash
python manage.py shell
>>> from bookings.models import BookingStatus
>>> BookingStatus.objects.create(name='PENDING_REFUND', category='REFUND', description='Refund pending')
>>> BookingStatus.objects.create(name='REFUND_INITIATED', category='REFUND', description='Refund initiated with gateway')
>>> BookingStatus.objects.create(name='REFUNDED', category='REFUND', description='Refund completed successfully')
>>> BookingStatus.objects.create(name='FAILED_REFUND', category='REFUND', description='Refund failed')
```

---

### 6. **UNIQUE CONSTRAINT VIOLATION - Payment.gateway_transaction_id**
**File:** `bookings/models.py` - Line 212  
**Severity:** 🟠 HIGH  
**Code:**
```python
gateway_transaction_id = models.CharField(max_length=255, unique=True)
```

**Problem:**
- `unique=True` without `null=True, blank=True`
- If migrating from existing Payment records with NULL or duplicate values, migration will fail
- Each payment MUST have a unique gateway ID

**Exception Type:** `django.db.IntegrityError: UNIQUE constraint failed`

**Suggested Fix:** Add null/blank or provide default:
```python
gateway_transaction_id = models.CharField(
    max_length=255, 
    unique=True,
    null=True,
    blank=True
)
# OR add db_constraint=False temporarily
```

---

### 7. **UNIQUE CONSTRAINT VIOLATION - Payment.idempotency_key**
**File:** `bookings/models.py` - Line 232  
**Severity:** 🟠 HIGH  
**Code:**
```python
idempotency_key = models.CharField(max_length=255, unique=True)
```

**Problem:**
- Same as gateway_transaction_id - no null/blank allowed
- Unique constraint will fail if duplicate values exist in legacy data

**Exception Type:** `django.db.IntegrityError: UNIQUE constraint failed`

**Solution:** Same as above - add null=True, blank=True

---

### 8. **String Reference to Through Model (Unconventional)**
**File:** `facilities/models.py` - Line 39  
**Severity:** 🟠 MEDIUM (works but nonstandard)  
**Code:**
```python
sports_types = models.ManyToManyField(
    SportType,
    through="sports_at_facility",
    related_name='facilities'
)
```

**Problem:**
- Through model name should be CamelCase: `"SportsAtFacility"` not `"sports_at_facility"`
- Django will auto-create table name but string reference might be ambiguous
- Will work but not following Django conventions

**Exception Type:** Could cause indirect field issues later

**Recommended Fix:**
```python
sports_types = models.ManyToManyField(
    SportType,
    through="SportsAtFacility",
    related_name='facilities'
)
```

---

## 🟡 MEDIUM PRIORITY ISSUES (Logic/Design Issues)

### 9. **Missing Space in ForeignKey Definition - FacilityReview**
**File:** `facilities/models.py` - Line 272  
**Severity:** 🟡 MEDIUM  
**Code:**
```python
booking=models.ForeignKey(Booking,on_delete=models.SET_NULL,related_name="reviews_for_booking",null=True)
```

**Problem:**
- Missing spaces around `=` - code style issue
- Will work but violates PEP 8 standards

**Solution:** Add proper spacing:
```python
booking = models.ForeignKey(
    Booking,
    on_delete=models.SET_NULL,
    related_name="reviews_for_booking",
    null=True
)
```

---

### 10. **Circular Dependency - FacilityReview.booking FK**
**File:** `facilities/models.py` - Line 272  
**Severity:** 🟡 MEDIUM  
**Code:**
```python
booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, related_name="reviews_for_booking", null=True)
```

**Problem:**
- FacilityReview in facilities app references Booking from bookings app
- Creates app dependency: facilities → bookings
- Could cause import issues if not managed carefully
- Already has circular import at top of file (Line 4)

**Solution:** Use string reference (already correct syntax-wise):
```python
booking = models.ForeignKey(
    'bookings.Booking',
    on_delete=models.SET_NULL,
    related_name="reviews_for_booking",
    null=True
)
```

---

### 11. **Foreign Key Required Without Default - Required Fields in Facility**
**File:** `facilities/models.py` - Lines 71, 72, 77  
**Severity:** 🟡 MEDIUM  
**Code:**
```python
price_per_hour = models.DecimalField(max_digits=10, decimal_places=2)  # Line 71
contact_phone = models.CharField(max_length=20)  # Line 77
contact_email = models.EmailField()  # Line 78
```

**Problem:**
- These are required fields (no null=True, blank=True, default)
- If Facility table has existing data, migration might fail with "column exists" error
- When existing data needs a value for new column, Django will prompt for default

**Exception Type:** `django.core.management.base.SystemExit` (interactive prompt during migration)

**Solution:** Add null=True temporarily or provide default value:
```python
price_per_hour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
contact_phone = models.CharField(max_length=20, blank=True, null=True)
contact_email = models.EmailField(blank=True, null=True)
```

---

### 12. **ON_DELETE=CASCADE May Cause Data Loss - Facility Bookings**
**File:** `bookings/models.py` - Line 40  
**Severity:** 🟡 MEDIUM  
**Code:**
```python
facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='bookings')
```

**Problem:**
- If a Facility is deleted, ALL bookings for that facility are deleted
- Could lose important historical booking data
- Might violate business requirements (bookings should be auditable)

**Recommendation:** Consider using `SET_NULL` instead:
```python
facility = models.ForeignKey(
    Facility,
    on_delete=models.SET_NULL,
    null=True,
    related_name='bookings'
)
```

---

### 13. **ON_DELETE=CASCADE May Delete Reviews - FacilityReview.sport_type**
**File:** `facilities/models.py` - Line 278  
**Severity:** 🟡 MEDIUM  
**Code:**
```python
sport_type = models.ForeignKey(
    SportType,
    on_delete=models.CASCADE,
    related_name='sport_reviews',
    null=True,
    blank=True,
)
```

**Problem:**
- If a SportType is deleted, all reviews for that sport are also deleted
- Loses review history
- Better approach: SET_NULL to preserve reviews without sport reference

**Recommendation:**
```python
sport_type = models.ForeignKey(
    SportType,
    on_delete=models.SET_NULL,
    related_name='sport_reviews',
    null=True,
    blank=True,
)
```

---

### 14. **Multiple Protections on BookingStatus Deletion**
**File:** `bookings/models.py` - Lines 42 & 155  
**Severity:** 🟡 MEDIUM  
**Code:**
```python
# Line 42 (Booking.status)
status = models.ForeignKey(
    BookingStatus,
    on_delete=models.PROTECT,
)

# Line 155 (BookingCancellation.refund_status)
refund_status = models.ForeignKey(
    BookingStatus,
    on_delete=models.PROTECT,
)
```

**Problem:**
- PROTECT on both prevents ANY deletion of BookingStatus records
- If you need to archive/deactivate statuses, you'll need to migrate all related records first
- Could make status management inflexible

**Recommendation:** Consider using `SET_NULL` with null=True or adding is_active field to BookingStatus (already done ✓):
```python
# Already has this - good!
is_active = models.BooleanField(default=True)
```

---

## 🔵 LOW PRIORITY ISSUES (Warnings/Best Practices)

### 15. **Missing Indexes for High-Query Fields**
**File:** `bookings/models.py` - Line 38  
**Severity:** 🔵 LOW  
**Code:**
```python
date = models.DateField()
start_time = models.TimeField()
```

**Problem:**
- These are frequently queried together but no composite index
- Performance issue, not migration issue
- Already has good indexes in Meta class ✓

**Status:** ✅ Already properly indexed in Meta

---

### 16. **Email Field Should Have Max/Min Length**
**File:** `users/models.py` - Line 19  
**Severity:** 🔵 LOW  
**Code:**
```python
email = models.EmailField(unique=True, db_index=True)
```

**Solution:** EmailField already validates, but consider max_length parameter

---

## 📋 MIGRATION EXECUTION CHECKLIST

Before running migrations:

- [ ] **FIX CIRCULAR IMPORTS** - Use string references for cross-app ForeignKeys
  - [ ] facilities/models.py Line 272: Change `Booking` to `'bookings.Booking'`
  
- [ ] **CREATE REQUIRED STATUS RECORDS** - After migration, create these in shell:
  - [ ] BookingStatus (BOOKING category): PENDING, CONFIRMED, PAID, COMPLETED, NO_SHOW
  - [ ] BookingStatus (REFUND category): PENDING_REFUND, REFUND_INITIATED, REFUNDED, FAILED_REFUND
  - [ ] FacilityTimeSlotStatus: AVAILABLE, BOOKED, RESERVED, MAINTENANCE, UNAVAILABLE
  - [ ] Role: ADMIN, FACILITY_OWNER, USER

- [ ] **HANDLE EXISTING DATA** - If migrating existing DB:
  - [ ] Add handles for unique constraints without null defaults
  - [ ] Provide data migration for gateway_transaction_id and idempotency_key
  
- [ ] **REVIEW ON_DELETE STRATEGIES**:
  - [ ] Consider SET_NULL for facility/booking relationship
  - [ ] Consider SET_NULL for sport_type/review relationship

---

## 🚀 RECOMMENDED MIGRATION ORDER

1. ✅ Run Django makemigrations:
   ```bash
   python manage.py makemigrations
   ```

2. ✅ Fix circular imports BEFORE running migrate

3. ✅ Run migrate:
   ```bash
   python manage.py migrate
   ```

4. ✅ Create Status Records (Role, BookingStatus, FacilityTimeSlotStatus)
   ```bash
   python manage.py shell
   # Run commands from sections #2, #3, #5 above
   ```

5. ✅ Create initial Facilities and Sports

6. ✅ Create initial FacilityTimeSlots

7. ✅ Test booking creation flow

---

## Summary Statistics

| Severity | Count | Issues |
|----------|-------|--------|
| 🔴 CRITICAL | 4 | Circular imports, Missing FK records (3x) |
| 🟠 HIGH | 2 | Unique constraints without null |
| 🟡 MEDIUM | 9 | ON_DELETE strategies, formatting, field requirements |
| 🔵 LOW | 2 | Best practices, performance |
| Total | **17** | |

**Most Critical:** Circular import in facilities/models.py Line 4 - FIX IMMEDIATELY
