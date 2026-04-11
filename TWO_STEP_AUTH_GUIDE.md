# Two-Step Authentication with OTP - Complete Guide

## Overview

The SportsBook platform now features a **complete two-step authentication system** with:

1. **OTP-based Signup** (Email or Phone)
2. **OTP Verification**
3. **Password-Protected Account Creation**
4. **Two-Step Login** (Identifier validation + Password authentication)
5. **Account Lockout** (After 5 failed login attempts for 24 hours)
6. **Password Hashing** (PBKDF2-SHA256 with Django's default)

---

## 🔐 Security Features

### Password Hashing
- **Algorithm**: PBKDF2 (Password-Based Key Derivation Function 2)
- **Hash Function**: SHA256
- **Iterations**: 260,000 (Django default)
- **Stored in**: `.env` file under `PASSWORD_HASHERS`

### OTP Security
- **Length**: 6 digits
- **Validity**: 5 minutes
- **Max Attempts**: 5 attempts before expiry
- **Storage**: Django Cache (in-memory for dev, Redis for prod)

### Login Security
- **Max Attempts**: 5 failed attempts
- **Lockout Duration**: 24 hours after max attempts
- **Attempt Tracking**: Database fields (`login_attempts`, `locked_until`)
- **IP Tracking**: Last login IP and device info stored
- **Two-Step Process**: Identifier verification + Password verification

---

## 📋 API Endpoints

### Step 1: Request OTP (Signup)

**Endpoint**: `POST /api/v1/users/request_otp/`

**Description**: Request OTP for signup with email or phone

**Request**:
```json
{
  "email": "user@example.com"
  // OR
  "phone_number": "9876543210"
}
```

**Response** (200 OK):
```json
{
  "message": "OTP sent successfully to your email",
  "identifier": "user@example.com",
  "type": "email",
  "validity": "5 minutes"
}
```

**Error Cases**:
- Email already registered: `{'error': 'This email is already registered.'}`
- Phone already registered: `{'error': 'This phone number is already registered.'}`
- Invalid phone (not 10 digits): `{'error': 'Phone number must be at least 10 digits.'}`

---

### Step 2: Verify OTP & Request Password Set

**Endpoint**: `POST /api/v1/users/verify_otp_signup/`

**Description**: Verify OTP received via email/phone

**Request**:
```json
{
  "email": "user@example.com",
  "otp": "123456",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response** (200 OK):
```json
{
  "message": "OTP verified successfully. Please set your password.",
  "verified_identifier": "user@example.com",
  "identifier_type": "email",
  "next_step": "Set password using /api/v1/users/set_password_after_otp/"
}
```

**Error Cases**:
- Invalid OTP: `{'otp': 'Invalid OTP. Please try again.', 'attempts_remaining': 3}`
- OTP Expired: `{'otp': 'OTP has expired. Please request a new one.', 'attempts_remaining': 0}`
- Max attempts exceeded: `{'otp': 'Maximum OTP attempts (5) exceeded. Please request a new OTP.'}`

---

### Step 3: Set Password & Create Account

**Endpoint**: `POST /api/v1/users/set_password_after_otp/`

**Description**: Set password and create permanent account entry

**Request**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!@#",
  "password_confirm": "SecurePass123!@#",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Password Requirements**:
- Minimum 8 characters
- At least 1 uppercase letter (A-Z)
- At least 1 lowercase letter (a-z)
- At least 1 digit (0-9)
- At least 1 special character (!@#$%^&*(),.?":{}|<>)

**Response** (201 Created):
```json
{
  "message": "Account created successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "user",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "role_name": "USER",
    "is_email_verified": true,
    "created_at": "2024-01-15T10:30:00Z"
  },
  "tokens": {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

**Error Cases**:
- Passwords don't match: `{'password': 'Passwords do not match.'}`
- Weak password: `{'password': 'Password must contain at least one uppercase letter.'}`

---

### Step 1: Login - Validate Identifier

**Endpoint**: `POST /api/v1/users/login_step1/`

**Description**: Verify that username/email/phone exists (immediate query)

**Request**:
```json
{
  "identifier": "user@example.com"  // OR "username" OR "9876543210"
}
```

**Response** (200 OK):
```json
{
  "message": "Valid identifier. Please proceed to login step 2 with password.",
  "identifier": "user@example.com",
  "identifier_type": "email",
  "next_step": "Call /api/v1/users/login_step2/ with identifier and password"
}
```

**Error Cases**:
- Email not found: `{'error': 'No account found with this email address.'}`
- Phone not found: `{'error': 'No account found with this phone number.'}`
- Username not found: `{'error': 'No account found with this username.'}`
- Invalid phone format: `{'error': 'Phone number must be at least 10 digits.'}`

---

### Step 2: Login - Authenticate with Password

**Endpoint**: `POST /api/v1/users/login_step2/`

**Description**: Authenticate with password and return JWT tokens

**Request**:
```json
{
  "identifier": "user@example.com",  // email, username, or phone
  "password": "SecurePass123!@#"
}
```

**Response** (200 OK):
```json
{
  "message": "Login successful",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "user",
    "email": "user@example.com",
    "role": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "role_name": "USER",
    "created_at": "2024-01-15T10:30:00Z"
  },
  "tokens": {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

**Error Cases**:
- Invalid password: `{'error': 'Invalid identifier or password.', 'attempts_remaining': 3}`
- Failed (2nd attempt): `{'error': 'Invalid identifier or password.', 'attempts_remaining': 2}`
- Failed (5th attempt): `{'error': 'Too many failed login attempts. Account locked for 24 hours.', 'locked_until': '2024-01-16T10:30:00Z'}`
- Account inactive: `{'error': 'This account has been deactivated.'}`
- Account locked: `{'error': 'Account is locked. Try again in 23 minutes.', 'locked_until': '2024-01-16T10:30:00Z'}`

---

### Resend OTP (If Not Received)

**Endpoint**: `POST /api/v1/users/resend_otp/`

**Description**: Resend OTP if user didn't receive it

**Request**:
```json
{
  "identifier": "user@example.com",
  "type": "email"  // OR "phone"
}
```

**Response** (200 OK):
```json
{
  "message": "OTP resent successfully to your email",
  "identifier": "user@example.com",
  "type": "email"
}
```

**Error Cases**:
- OTP still valid: `{'error': 'OTP already sent. Please wait for it to expire before requesting a new one.', 'validity': '5 minutes'}}`

---

## 🔄 Complete User Journey

### Signup Flow
```
1. User clicks "Sign Up"
2. Enters email/phone → POST /api/v1/users/request_otp/
3. Receives OTP via email/SMS
4. Enters OTP → POST /api/v1/users/verify_otp_signup/
5. Enters password → POST /api/v1/users/set_password_after_otp/
6. Account created + JWT tokens returned
7. User automatically logged in
```

### Login Flow
```
1. User clicks "Log In"
2. Enters username/email/phone → POST /api/v1/users/login_step1/
3. System validates identifier exists (immediate query)
4. If valid, prompts for password
5. User enters password → POST /api/v1/users/login_step2/
6. System verifies password
7. If correct → JWT tokens returned, user logged in
8. If wrong → Attempts incremented, user locked after 5 failed attempts
```

---

## 📊 Database Fields Used

### User Model Fields
- `email` - User email (unique, indexed)
- `phone_number` - User phone (unique, 10 digits)
- `username` - Auto-generated from email (unique)
- `password` - Hashed with PBKDF2-SHA256
- `role` - FK to Role model
- `login_attempts` - Counter for failed logins (reset on success)
- `locked_until` - DateTime when account lockout expires
- `is_email_verified` - Set to True after OTP verification
- `is_phone_verified` - Set to True after OTP verification
- `last_login_ip` - IP address of last login
- `last_login_device` - Device/User-Agent of last login

### Cache Storage (For OTP)
- `otp:email:{email}` - OTP code (5 min expiry)
- `otp:phone:{phone}` - OTP code (5 min expiry)
- `otp_attempts:email:{email}` - Attempt counter
- `otp_attempts:phone:{phone}` - Attempt counter

---

## ⚙️ Configuration (.env)

### OTP Settings
```
OTP_LENGTH=6                    # 6-digit OTP
OTP_VALIDITY_DURATION=5         # 5 minutes
OTP_MAX_ATTEMPTS=5              # Max OTP verification attempts
```

### Login Settings
```
LOGIN_MAX_ATTEMPTS=5            # Max failed login attempts
LOGIN_LOCKOUT_DURATION=24       # Account lockout (hours)
```

### Password Hashing
```
PASSWORD_HASHERS=django.contrib.auth.hashers.PBKDF2PasswordHasher,...
```

### Cache Backend
```
# Development (Local Memory):
CACHE_BACKEND=django.core.cache.backends.locmem.LocMemCache

# Production (Redis recommended):
CACHE_BACKEND=django_redis.cache.RedisCache
CACHE_URL=redis://localhost:6379/1
```

### Email Configuration
```
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

---

## 🧪 Testing the APIs

### Test Signup
```bash
# Step 1: Request OTP
curl -X POST http://localhost:8000/api/v1/users/request_otp/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'

# Step 2: Verify OTP (use OTP from console/email)
curl -X POST http://localhost:8000/api/v1/users/verify_otp_signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "otp": "123456",
    "first_name": "Test",
    "last_name": "User"
  }'

# Step 3: Set Password
curl -X POST http://localhost:8000/api/v1/users/set_password_after_otp/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!@#",
    "password_confirm": "SecurePass123!@#",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### Test Login
```bash
# Step 1: Validate Identifier
curl -X POST http://localhost:8000/api/v1/users/login_step1/ \
  -H "Content-Type: application/json" \
  -d '{"identifier": "test@example.com"}'

# Step 2: Authenticate with Password
curl -X POST http://localhost:8000/api/v1/users/login_step2/ \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "test@example.com",
    "password": "SecurePass123!@#"
  }'
```

---

## 🔒 Security Best Practices

### For Deployment
1. Set `DEBUG=False` in `.env`
2. Use HTTPS for all connections
3. Set `SESSION_COOKIE_SECURE=True`
4. Use Redis for cache backend (not local memory)
5. Configure real email/SMS providers
6. Set strong `SECRET_KEY` in `.env`
7. Enable CSRF protection
8. Rate limit OTP and login endpoints

### Password Policy
- Enforce minimum 12 characters in production
- Require password change every 90 days
- Prevent reuse of last 5 passwords
- Implement password strength meter on frontend

### OTP Policy
- Send OTP via both email and SMS for 2FA
- Rate limit OTP requests (e.g., 1 per minute)
- Log all OTP attempts for audit trail
- Clear OTPs after successful verification

---

## 📝 Error Handling

All endpoints return appropriate HTTP status codes:

- **200 OK**: Request successful
- **201 Created**: Resource created
- **400 Bad Request**: Invalid input validation
- **401 Unauthorized**: Authentication failed
- **404 Not Found**: Resource not found
- **429 Too Many Requests**: Rate limit exceeded
- **500 Internal Server Error**: Server error

---

## 🚀 Future Enhancements

1. **2FA with OTP**: Add optional 2FA after login
2. **SMS Provider Integration**: Implement Twilio/AWS SNS for SMS OTP
3. **Backup Codes**: Generate recovery/backup codes for account recovery
4. **Social Login**: Add Google/GitHub OAuth login
5. **Biometric Auth**: Support fingerprint/face recognition
6. **IP Whitelist**: Allow users to whitelist trusted IPs
7. **Device Management**: Let users manage trusted devices
8. **Login Notifications**: Email user on login from new device

---

**Status**: ✅ Ready for Testing  
**Version**: 1.0.0  
**Last Updated**: 2024-01-15
