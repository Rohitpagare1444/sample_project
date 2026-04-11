# User Model Refactoring - Migration Guide

## Overview
This document outlines the refactoring of the User model and related changes for Phase 1.

## Changes Made

### 1. New Models Created
- **Role**: Centralized role management (ADMIN, FACILITY_OWNER, USER)
- **UserBookingStats**: Track user booking metrics (denormalized for performance)
- **UserFacilityRating**: User ratings for facilities (M2M-like relationship)

### 2. User Model Refactoring
- ✅ Removed rating fields (rating, total_reviews)
- ✅ Added role FK to Role model (instead of CharField)
- ✅ Added auto-generation of username from email
- ✅ Added multi-factor authentication support (OTP fields)
- ✅ Added password hashing confirmation (via AbstractUser)
- ✅ Added account locking support (login security)
- ✅ Added multi-login field support (email, username, phone)

### 3. Custom Authentication Backend
- Created `users/authentication.py`
- Supports login via: username OR email OR phone_number
- All with password authentication
- OTP authentication placeholder for future implementation

### 4. New Serializers
- **RoleSerializer**: Role CRUD operations
- **UserRegistrationSerializer**: Extended registration with validation
- **UserBookingStatsSerializer**: Booking statistics display
- **UserFacilityRatingSerializer**: Facility rating operations
- **UserVerificationSerializer**: Email/SMS verification tracking
- Updated **UserSerializer** and **UserDetailSerializer** with new role FK

### 5. New ViewSets & Endpoints
- **RoleViewSet**: `/api/v1/roles/` - Role management (admin only)
- **UserFacilityRatingViewSet**: `/api/v1/facility-ratings/` - Manage facility ratings
- **UserVerificationViewSet**: `/api/v1/verifications/` - View verification status
- **UserViewSet** endpoints added:
  - `GET /api/v1/users/{id}/booking-stats/` - Get booking statistics
  - `GET /api/v1/users/{id}/facility-ratings/` - List ratings by user
  - `POST /api/v1/users/{id}/rate-facility/` - Create facility rating

### 6. Settings Configuration
- Added custom authentication backends in `settings.py`
- `AUTHENTICATION_BACKENDS` now includes:
  - `MultiFieldAuthenticationBackend`
  - `OTPAuthenticationBackend`

## Pre-Migration Checklist

### Before Running Migrations

1. **Database Backup** (Production only)
   ```bash
   # MySQL backup
   mysqldump -u root sportsbook_db > backup_$(date +%Y%m%d).sql
   ```

2. **Update Environment Variables** (if needed)
   - Verify `.env` file has correct database credentials
   - Ensure `DEBUG=True` for development

3. **Install new packages** (if any)
   ```bash
   pip install -r requirements.txt
   ```

### Migration Steps

1. **Create migrations** (from workspace root)
   ```bash
   python manage.py makemigrations
   ```
   
   Expected output:
   - Create migration for Role model
   - Create migration for User model changes
   - Create migration for UserBookingStats
   - Create migration for UserFacilityRating
   - Create migration for updated Verification

2. **Review migrations**
   ```bash
   # Check the migration files to ensure they're correct
   ls users/migrations/  # Should see new numbered migration files
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```
   
   This will:
   - Create all new tables
   - Update User table structure
   - Create indexes

4. **Load initial role data**
   ```bash
   python manage.py initialize_roles
   ```
   
   Expected output:
   ```
   ✓ Created role: ADMIN
   ✓ Created role: FACILITY_OWNER
   ✓ Created role: USER
   ✓ Successfully initialized 3 new roles
   ```

5. **Verify migrations**
   ```bash
   python manage.py showmigrations users
   ```
   
   All should show [X] indicating they're applied

## Post-Migration Steps

### 1. Create Superuser/Admin Account
```bash
python manage.py createsuperuser
# This will now create an admin user with ADMIN role
```

### 2. Test API Endpoints

Test authentication with multiple fields:
```bash
# Login with email
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user@example.com", "password": "your-password"}'

# Login with username
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "johnsmith", "password": "your-password"}'

# Login with phone
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "+919876543210", "password": "your-password"}'
```

Test user registration:
```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "phone_number": "+919876543210",
    "first_name": "John",
    "last_name": "Doe",
    "password": "strong-password-123",
    "password_confirm": "strong-password-123"
  }'
```

Test facility rating:
```bash
# User rates a facility after booking
curl -X POST http://localhost:8000/api/v1/users/{{user-id}}/rate-facility/ \
  -H "Authorization: Bearer {{access-token}}" \
  -H "Content-Type: application/json" \
  -d '{
    "facility": "facility-uuid",
    "rating": 4,
    "title": "Nice venue",
    "review_text": "Great experience",
    "verified_booking": true
  }'
```

### 3. Update Existing Users (if migrating from old User model)
- Users will need to have roles assigned
- This can be done via management command or admin panel

## Data Migration Notes

### If Migrating Existing User Data

Create a data migration to associate existing users with roles:
```bash
python manage.py makemigrations users --name "assign_user_roles" --empty --no-header
```

Then edit the migration to assign roles to existing users.

## Known Issues & Considerations

1. **Username Auto-generation**: 
   - Usernames are auto-generated from email (part before @)
   - If email is "john.doe@example.com", username will be "john"
   - If collision exists, Django will handle uniqueness

2. **Role Assignment on Registration**:
   - All new users get DEFAULT 'USER' role
   - Facility owners need to be upgraded by admin

3. **Existing FacilityReview Model**:
   - FacilityReview in facilities/models.py is similar to UserFacilityRating
   - Both can coexist; consolidation can be done in Phase 2

4. **Password Hashing**:
   - Django's AbstractUser already hashes passwords
   - No changes needed; it's automatic

## Database Schema Changes

### New Tables
```sql
CREATE TABLE users_role (
  id CHAR(36),
  name VARCHAR(50) UNIQUE,
  description LONGTEXT,
  permissions JSON,
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME,
  updated_at DATETIME,
  PRIMARY KEY (id)
);

CREATE TABLE users_booking_stats (
  id CHAR(36),
  user_id CHAR(36) UNIQUE,
  total_bookings INT DEFAULT 0,
  successful_bookings INT DEFAULT 0,
  cancelled_bookings INT DEFAULT 0,
  no_show_bookings INT DEFAULT 0,
  total_amount_spent DECIMAL(15,2) DEFAULT 0,
  total_refunded DECIMAL(15,2) DEFAULT 0,
  average_rating_given FLOAT DEFAULT 0,
  total_reviews_given INT DEFAULT 0,
  created_at DATETIME,
  updated_at DATETIME,
  PRIMARY KEY (id),
  FOREIGN KEY (user_id) REFERENCES users_user(id)
);

CREATE TABLE users_facility_rating (
  id CHAR(36),
  user_id CHAR(36),
  facility_id CHAR(36),
  rating INT,
  title VARCHAR(255),
  review_text LONGTEXT,
  verified_booking BOOLEAN,
  helpful_count INT DEFAULT 0,
  unhelpful_count INT DEFAULT 0,
  created_at DATETIME,
  updated_at DATETIME,
  PRIMARY KEY (id),
  UNIQUE KEY (user_id, facility_id),
  FOREIGN KEY (user_id) REFERENCES users_user(id),
  FOREIGN KEY (facility_id) REFERENCES facilities_facility(id)
);
```

### Modified Tables
```sql
-- users_user table will be modified to:
-- - Add: role_id (FK to users_role)
-- - Add: otp_secret, otp_enabled
-- - Add: last_login_ip, last_login_device, login_attempts, locked_until
-- - Add: is_phone_verified, last_password_changed
-- - Remove: rating, total_reviews
-- - Update: username to be auto-generated from email
```

## Rollback Plan

If something goes wrong:

1. **Restore database from backup**
   ```bash
   mysql -u root sportsbook_db < backup_*.sql
   ```

2. **Revert to previous code version**
   ```bash
   git checkout <previous-commit>
   ```

3. **Delete new migrations** (if needed)
   ```bash
   rm users/migrations/000X_*.py  # Delete failing migration
   ```

## Quick Status Check

After migration, verify everything:

```bash
# Check database tables
python manage.py dbshell
SHOW TABLES LIKE 'users_%';

# Check migrations
python manage.py showmigrations users

# Access admin panel
# Navigate to: http://localhost:8000/admin/
```

## Next Steps

1. ✅ All refactoring code is ready
2. ⏳ Awaiting to run: `python manage.py makemigrations`
3. ⏳ Awaiting to run: `python manage.py migrate`
4. ⏳ Awaiting to run: `python manage.py initialize_roles`
5. ⏳ Then: Run tests to verify everything works
