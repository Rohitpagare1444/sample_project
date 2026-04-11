# SportsBook API - User Model Refactoring Guide

## 🎯 API Changes Overview

### New Endpoints Added

#### 1. Role Management (Admin Only)
```
GET    /api/v1/roles/                      List all roles
POST   /api/v1/roles/                      Create new role (admin)
GET    /api/v1/roles/{id}/                 Get role details
PUT    /api/v1/roles/{id}/                 Update role (admin)
DELETE /api/v1/roles/{id}/                 Delete role (admin)
```

#### 2. Facility Ratings (Public)
```
GET    /api/v1/facility-ratings/           List all ratings (paginated)
POST   /api/v1/facility-ratings/           Create new rating (authenticated)
GET    /api/v1/facility-ratings/{id}/      Get rating details
PUT    /api/v1/facility-ratings/{id}/      Update own rating
DELETE /api/v1/facility-ratings/{id}/      Delete own rating
```

Query Parameters:
```
?facility_id=<uuid>                        Filter by facility
?rating=4                                  Filter by rating
?search=<text>                             Search in reviews
```

#### 3. User Verification Status (Authenticated Users)
```
GET    /api/v1/verifications/              List own verifications
GET    /api/v1/verifications/{id}/         Get verification status
```

#### 4. Enhanced User Endpoints

##### New Actions on /api/v1/users/
```
GET    /api/v1/users/{id}/booking-stats/   Get user booking statistics
GET    /api/v1/users/{id}/facility-ratings/ List all ratings by user
POST   /api/v1/users/{id}/rate-facility/   Rate a facility
POST   /api/v1/users/verify-email/         Verify email with token
```

##### Updated /me Endpoint
```
GET    /api/v1/users/me/                   Get current user (now with stats)
PUT    /api/v1/users/me/                   Update profile (same as before)
```

---

## 📝 Request/Response Examples

### 1. Register New User
**Endpoint**: `POST /api/v1/users/`

**Request**:
```json
{
  "email": "john.doe@example.com",
  "phone_number": "+919876543210",
  "first_name": "John",
  "last_name": "Doe",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!"
}
```

**Response** (201 Created):
```json
{
  "message": "User registered successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "john",  // ← AUTO-GENERATED from email!
    "email": "john.doe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+919876543210",
    "role": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "role_name": "USER",  // ← Default role assigned
    "is_email_verified": false,
    "is_phone_verified": false,
    "is_active": true,
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

### 2. Login with Multiple Fields
**Endpoint**: `POST /api/v1/auth/token/`

**Option A - Login with Email**:
```json
{
  "username": "john.doe@example.com",
  "password": "SecurePass123!"
}
```

**Option B - Login with Username**:
```json
{
  "username": "john",
  "password": "SecurePass123!"
}
```

**Option C - Login with Phone**:
```json
{
  "username": "+919876543210",
  "password": "SecurePass123!"
}
```

**Response** (200 OK - All three options work!):
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### 3. Get User Profile with Stats
**Endpoint**: `GET /api/v1/users/me/`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john",
  "email": "john.doe@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone_number": "+919876543210",
  "role": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "role_name": "USER",
  "bio": "Sports enthusiast",
  "profile_image": "https://example.com/media/profile_images/john.jpg",
  "is_email_verified": true,
  "is_phone_verified": false,
  "is_active": true,
  "last_login_ip": "192.168.1.100",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-16T14:45:00Z",
  "booking_stats": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "total_bookings": 15,
    "successful_bookings": 14,
    "cancelled_bookings": 1,
    "no_show_bookings": 0,
    "total_amount_spent": "5250.00",
    "total_refunded": "300.00",
    "average_rating_given": 4.2,
    "total_reviews_given": 12,
    "cancellation_rate": 6.67,
    "success_rate": 93.33,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-16T14:45:00Z"
  },
  "profile_completion": 85.5  // ← NEW: Shows profile % complete
}
```

### 4. Get Booking Statistics
**Endpoint**: `GET /api/v1/users/{user_id}/booking-stats/`

**Response** (200 OK):
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "total_bookings": 15,
  "successful_bookings": 14,
  "cancelled_bookings": 1,
  "no_show_bookings": 0,
  "total_amount_spent": "5250.00",
  "total_refunded": "300.00",
  "average_rating_given": 4.2,
  "total_reviews_given": 12,
  "cancellation_rate": 6.67,
  "success_rate": 93.33,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-16T14:45:00Z"
}
```

### 5. Rate a Facility
**Endpoint**: `POST /api/v1/users/{user_id}/rate-facility/`

**Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request**:
```json
{
  "facility": "770e8400-e29b-41d4-a716-446655440002",
  "rating": 5,
  "title": "Best basketball court in town!",
  "review_text": "Excellent facilities, great atmosphere, friendly staff. Highly recommended!",
  "verified_booking": true
}
```

**Response** (201 Created):
```json
{
  "message": "Facility rated successfully",
  "rating": {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "user": "550e8400-e29b-41d4-a716-446655440000",
    "user_email": "john.doe@example.com",
    "facility": "770e8400-e29b-41d4-a716-446655440002",
    "facility_name": "Central Sports Complex",
    "rating": 5,
    "title": "Best basketball court in town!",
    "review_text": "Excellent facilities, great atmosphere, friendly staff. Highly recommended!",
    "verified_booking": true,
    "helpful_count": 0,
    "unhelpful_count": 0,
    "helpfulness_ratio": 0,
    "created_at": "2024-01-16T14:50:00Z",
    "updated_at": "2024-01-16T14:50:00Z"
  }
}
```

### 6. Get User's Facility Ratings
**Endpoint**: `GET /api/v1/users/{user_id}/facility-ratings/`

**Query Parameters**:
```
?page=1                                    Pagination
?search=basketball                         Search in reviews
?rating=4                                  Filter by rating
```

**Response** (200 OK):
```json
{
  "count": 8,
  "next": "http://localhost:8000/api/v1/users/550e8400.../facility-ratings/?page=2",
  "previous": null,
  "results": [
    {
      "id": "880e8400-e29b-41d4-a716-446655440003",
      "user": "550e8400-e29b-41d4-a716-446655440000",
      "user_email": "john.doe@example.com",
      "facility": "770e8400-e29b-41d4-a716-446655440002",
      "facility_name": "Central Sports Complex",
      "rating": 5,
      "title": "Best basketball court in town!",
      "review_text": "Excellent facilities, great atmosphere...",
      "verified_booking": true,
      "helpful_count": 3,
      "unhelpful_count": 0,
      "helpfulness_ratio": 100.0,
      "created_at": "2024-01-16T14:50:00Z",
      "updated_at": "2024-01-16T14:50:00Z"
    },
    // ... more ratings
  ]
}
```

### 7. List All Facility Ratings (Public)
**Endpoint**: `GET /api/v1/facility-ratings/`

**Query Parameters**:
```
?facility_id=770e8400...     Filter by facility
?search=basketball           Search reviews
?ordering=-rating            Order by rating (desc)
?page=1                      Pagination
```

**Response** (200 OK):
```json
{
  "count": 245,
  "next": "http://localhost:8000/api/v1/facility-ratings/?page=2",
  "previous": null,
  "results": [
    {
      "id": "880e8400-e29b-41d4-a716-446655440003",
      "user": "550e8400-e29b-41d4-a716-446655440000",
      "user_email": "john.doe@example.com",
      "facility": "770e8400-e29b-41d4-a716-446655440002",
      "facility_name": "Central Sports Complex",
      "rating": 5,
      "title": "Best basketball court in town!",
      "review_text": "Excellent facilities...",
      "verified_booking": true,
      "helpful_count": 42,
      "unhelpful_count": 2,
      "helpfulness_ratio": 95.5,
      "created_at": "2024-01-16T14:50:00Z",
      "updated_at": "2024-01-16T14:50:00Z"
    },
    // ... more ratings
  ]
}
```

### 8. Manage Roles (Admin)
**Endpoint**: `GET /api/v1/roles/`

**Response** (200 OK):
```json
[
  {
    "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "name": "ADMIN",
    "description": "Administrator with full access to all features",
    "permissions": [
      "create_facility",
      "edit_facility",
      "delete_facility",
      "view_bookings",
      "manage_users",
      "view_analytics"
    ],
    "is_active": true,
    "created_at": "2024-01-15T09:00:00Z"
  },
  {
    "id": "4ga96f75-6828-5673-c4gd-3d074g77bfb7",
    "name": "FACILITY_OWNER",
    "description": "Facility owner who manages their sports venue",
    "permissions": [
      "create_facility",
      "edit_facility",
      "delete_facility",
      "view_own_bookings",
      "manage_timeslots",
      "view_own_analytics"
    ],
    "is_active": true,
    "created_at": "2024-01-15T09:00:00Z"
  },
  {
    "id": "5hb07g86-7939-6784-d5he-4e185h88cgg8",
    "name": "USER",
    "description": "Regular user who books facilities",
    "permissions": [
      "view_facilities",
      "create_booking",
      "cancel_booking",
      "rate_facility",
      "view_own_bookings"
    ],
    "is_active": true,
    "created_at": "2024-01-15T09:00:00Z"
  }
]
```

---

## 🔄 What Changed from User Perspective

### Before (Old API)
```
User had built-in rating field       ❌
Username was required input          ❌
Could only login with username       ❌
No booking statistics                ❌
Role was a text choice               ❌
```

### After (New API)
```
User ratings moved to UserFacilityRating ✅
Username auto-generated from email   ✅
Can login with email/username/phone  ✅
Booking statistics in own endpoint   ✅
Roles are managed in database        ✅
```

---

## 🛡️ Permission Levels

### Public Endpoints (No Auth Required)
- `GET /api/v1/facility-ratings/` - View all ratings
- `GET /api/v1/facility-ratings/{id}/` - View single rating

### Authenticated Endpoints (Any Logged-In User)
- `GET /api/v1/users/me/` - Own profile
- `PUT /api/v1/users/me/` - Update own profile
- `POST /api/v1/users/{id}/rate-facility/` - Rate (only own user)
- `GET /api/v1/users/{id}/booking-stats/` - View stats (only own user)
- `GET /api/v1/verifications/` - View own verifications

### Admin-Only Endpoints
- `GET /api/v1/roles/` - List roles
- `POST /api/v1/roles/` - Create role
- `PUT /api/v1/roles/{id}/` - Edit role
- `DELETE /api/v1/users/{id}/` - Delete user

---

## 🧪 Testing the APIs

### 1. Register and Login
```bash
# Register
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!"
  }'

# Login with email
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "test@example.com", "password": "TestPass123!"}'
```

### 2. Check Profile
```bash
curl http://localhost:8000/api/v1/users/me/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

### 3. Rate a Facility
```bash
curl -X POST http://localhost:8000/api/v1/users/{user_id}/rate-facility/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "facility": "<facility_id>",
    "rating": 5,
    "title": "Great!",
    "review_text": "Amazing experience"
  }'
```

---

## 📊 Data Models

### User Model Structure
```
User
├── UUID id (primary key)
├── String username (auto-generated from email)
├── String email (unique)
├── String phone_number (optional)
├── FK role → Role
├── String password (hashed)
├── String first_name, last_name
├── String bio, profile_image
├── OTP fields (future 2FA)
├── Security fields (lock, attempts)
├── DateTime is_email_verified, is_phone_verified
└── DateTime created_at, updated_at
```

### Role Model Structure
```
Role
├── UUID id
├── String name (unique: ADMIN, FACILITY_OWNER, USER)
├── String description
├── JSON permissions (list of permission codes)
├── Boolean is_active
└── DateTime created_at, updated_at
```

### UserBookingStats Model Structure
```
UserBookingStats
├── UUID id
├── FK user (1:1 relationship)
├── Integer total_bookings, successful, cancelled, no_show
├── Decimal total_spent, total_refunded
├── Float average_rating_given
├── Integer total_reviews_given
└── DateTime created_at, updated_at
```

### UserFacilityRating Model Structure
```
UserFacilityRating
├── UUID id
├── FK user → User
├── FK facility → Facility
├── Integer rating (1-5)
├── String title, review_text
├── Boolean verified_booking
├── Integer helpful_count, unhelpful_count
└── DateTime created_at, updated_at
```

---

## 🎓 Key Concepts

### 1. Auto-Generated Username
```
Email: john.doe@example.com
→ Username: john (part before @)
```

### 2. Multi-Field Login
```
Any of these work:
- username: john
- email: john.doe@example.com
- phone: +919876543210
All combined with same password
```

### 3. Denormalized Stats
```
Instead of aggregating bookings each time:
SELECT COUNT(*) FROM bookings WHERE user_id = X

We store pre-calculated stats:
SELECT * FROM user_booking_stats WHERE user_id = X
Result in 1 query instead of counting
```

### 4. Facility Ratings
```
User can rate many facilities
Each facility can be rated by many users
Separate table tracks all ratings
Parent User model has no rating field
```

---

**Status**: ✅ Ready to Deploy  
**API Version**: 1.0.0  
**Documentation**: Complete
