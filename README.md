# SportsBook - Sports Facility Booking Platform

A production-grade sports booking platform similar to BookMyShow, built with Django Rest Framework. This is a comprehensive backend implementation demonstrating advanced Django concepts including scalability, optimization, and enterprise patterns.

## Project Structure

```
sportsbook/
├── sportsbook/              # Main project configuration
│   ├── settings.py         # Django settings (MySQL, DRF, JWT)
│   ├── urls.py             # Main URL router
│   ├── wsgi.py             # WSGI application
│   └── asgi.py             # ASGI application (for async)
│
├── users/                  # User management
│   ├── models.py          # User, UserVerification, UserPreferences
│   ├── views.py           # UserViewSet - REST endpoints
│   ├── serializers.py     # User serializers
│   └── admin.py           # Django admin configuration
│
├── facilities/            # Sports facility management
│   ├── models.py         # Facility, SportType, Amenity, Review, Image
│   ├── views.py          # FacilityViewSet - REST endpoints
│   ├── serializers.py    # Facility serializers
│   └── admin.py
│
├── timeslots/            # Time slot management
│   ├── models.py         # TimeSlot model
│   ├── views.py          # TimeSlotViewSet - REST endpoints
│   ├── serializers.py    # TimeSlot serializers
│   └── admin.py
│
├── bookings/             # Booking & payment management
│   ├── models.py         # Booking, Payment, BookingCancellation
│   ├── views.py          # BookingViewSet - REST endpoints
│   ├── serializers.py    # Booking serializers
│   └── admin.py
│
├── core/                 # Shared utilities (for later)
│   └── models.py
│
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (local)
├── .env.example         # Environment template
└── .gitignore          # Git ignore rules
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- MySQL 8.0+
- Git

### Step 1: Clone & Setup Environment

```bash
# Navigate to project
cd d:\Django_project\sample_project

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies (already done)
pip install -r requirements.txt
```

### Step 2: MySQL Database Setup

**Create database:**
```bash
# Open MySQL
mysql -u root -p

# Create database (replace 'password' with your MySQL root password)
CREATE DATABASE sportsbook_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'sportsbook_user'@'localhost' IDENTIFIED BY 'sportsbook_password';
GRANT ALL PRIVILEGES ON sportsbook_db.* TO 'sportsbook_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### Step 3: Configure Environment Variables

Update `.env` file:
```env
# Database
DB_NAME=sportsbook_db
DB_USER=sportsbook_user
DB_PASSWORD=sportsbook_password
DB_HOST=127.0.0.1
DB_PORT=3306

# Django
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# JWT
JWT_SECRET_KEY=your-jwt-secret-here
```

### Step 4: Run Migrations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Step 5: Load Sample Data (Optional)

```bash
# Create some sample sports types
python manage.py shell

# Inside shell:
from facilities.models import SportType
SportType.objects.create(name='Tennis', description='Tennis courts')
SportType.objects.create(name='Badminton', description='Badminton courts')
SportType.objects.create(name='Basketball', description='Basketball courts')
SportType.objects.create(name='Swimming', description='Swimming pools')
exit()
```

### Step 6: Run Development Server

```bash
# Start server on http://localhost:8000
python manage.py runserver

# API browsable root
http://localhost:8000/api/v1/
```

---

## API Endpoints Overview

### Authentication
```
POST   /api/v1/auth/token/              - Get JWT token (login)
POST   /api/v1/auth/token/refresh/      - Refresh token
```

### Users (User Management)
```
GET    /api/v1/users/                   - List all users
POST   /api/v1/users/                   - Register new user
GET    /api/v1/users/{id}/              - Get user profile
GET    /api/v1/users/me/                - Get current user profile
PUT    /api/v1/users/me/                - Update current user profile
GET    /api/v1/users/{id}/preferences/  - Get user preferences
PUT    /api/v1/users/{id}/preferences/  - Update user preferences
```

### Facilities (Sports Venue Management)
```
GET    /api/v1/facilities/              - List all facilities (with filters)
POST   /api/v1/facilities/              - Create facility (owner only)
GET    /api/v1/facilities/{id}/         - Get facility detail
PUT    /api/v1/facilities/{id}/         - Update facility (owner only)
DELETE /api/v1/facilities/{id}/         - Delete facility (owner only)
GET    /api/v1/facilities/{id}/reviews/ - Get facility reviews
POST   /api/v1/facilities/{id}/review/  - Post review
GET    /api/v1/facilities/{id}/availability/ - Check availability
GET    /api/v1/sports/                  - List all sports types
```

### Time Slots (Availability Management)
```
GET    /api/v1/timeslots/               - List time slots
POST   /api/v1/timeslots/               - Create time slot (owner only)
GET    /api/v1/timeslots/{id}/          - Get time slot detail
PUT    /api/v1/timeslots/{id}/          - Update time slot (owner only)
DELETE /api/v1/timeslots/{id}/          - Delete time slot (owner only)
GET    /api/v1/timeslots/facility_available/ - Get available slots for facility/date
```

### Bookings (Reservations)
```
GET    /api/v1/bookings/                - List my bookings
POST   /api/v1/bookings/                - Create booking
GET    /api/v1/bookings/{id}/           - Get booking detail
POST   /api/v1/bookings/{id}/cancel/    - Cancel booking
GET    /api/v1/bookings/{id}/receipt/   - Get booking receipt
GET    /api/v1/bookings/upcoming/       - Get upcoming bookings
GET    /api/v1/bookings/past/           - Get past bookings
GET    /api/v1/bookings/statistics/     - Get booking statistics
```

---

## Example API Usage

### 1. Register User
```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_user",
    "email": "john@example.com",
    "password": "secure_password123",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "9876543210",
    "role": "USER"
  }'
```

### 2. Get JWT Token (Login)
```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_user",
    "password": "secure_password123"
  }'

# Response:
# {
#   "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
#   "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
# }
```

### 3. List Facilities (Paginated)
```bash
curl http://localhost:8000/api/v1/facilities/?page=1&limit=20
```

### 4. Create Facility (Facility Owner)
```bash
curl -X POST http://localhost:8000/api/v1/facilities/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Downtown Tennis Complex",
    "description": "Premium tennis courts with lighting",
    "sports_type_ids": ["uuid-of-tennis"],
    "address": "123 Sports Street",
    "city": "New York",
    "state": "NY",
    "postal_code": "10001",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "price_per_hour": 50,
    "contact_phone": "2125551234",
    "contact_email": "contact@tennis.com"
  }'
```

### 5. Create Time Slot
```bash
curl -X POST http://localhost:8000/api/v1/timeslots/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "facility_id": "uuid-of-facility",
    "date": "2026-04-10",
    "start_time": "09:00",
    "end_time": "10:00",
    "available_spots": 1,
    "status": "AVAILABLE"
  }'
```

### 6. Get Available Slots for a Facility
```bash
curl "http://localhost:8000/api/v1/timeslots/facility_available/?facility_id=uuid-of-facility&date=2026-04-10"
```

### 7. Create Booking
```bash
curl -X POST http://localhost:8000/api/v1/bookings/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "time_slot_id": "uuid-of-timeslot",
    "number_of_participants": 2,
    "participant_names": ["John Doe", "Jane Smith"],
    "special_requests": "Need extra balls"
  }'
```

### 8. Cancel Booking
```bash
curl -X POST http://localhost:8000/api/v1/bookings/uuid-of-booking/cancel/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "reason": "USER_INITIATED",
    "description": "Schedule conflict"
  }'
```

---

## Key Features Implemented in Phase 1

✅ **User Management**
- Custom User model with roles (ADMIN, FACILITY_OWNER, USER)
- User registration and authentication
- JWT token-based authentication
- User preferences management

✅ **Facility Management**
- Create, read, update, delete facilities
- Multiple sports types per facility
- Facility amenities and images
- Reviews and ratings system
- Search and filtering by location, sport, price, rating

✅ **Time Slot Management**
- Create and manage availability
- Status tracking (AVAILABLE, BOOKED, MAINTENANCE)
- Spot availability management
- Custom pricing per slot

✅ **Booking System**
- Create bookings
- Booking status tracking
- Automatic booking reference generation
- Cancellation with refund tracking
- Booking receipt generation

✅ **REST API**
- RESTful endpoints for all resources
- Pagination and filtering
- Search functionality
- Proper HTTP status codes
- Comprehensive error handling
- JWT authentication

✅ **Database**
- MySQL integration
- Optimized schema with indexes
- Proper relationships and constraints
- Character set support (utf8mb4)

---

## Architecture Insights

### Models Relationships
```
User (1) ──→ (Many) Facilities → SportType
          ──→ (Many) Bookings ──→ TimeSlot
          ──→ (Many) Reviews ──→ Facilities

Facility (1) ──→ (Many) TimeSlots
            ──→ (Many) Bookings
            ──→ (Many) Reviews

TimeSlot (1) ──→ (Many) Bookings

Booking (1) ──→ (1) Payment
        ──→ (Many) Cancellations
```

### Database Indexes
Strategic indexes for fast queries:
- User: `email`, `role`, `created_at`
- Facility: `owner`, `city`, `status`, `rating`
- TimeSlot: `facility+date`, `status`
- Booking: `user+status`, `facility`, `status`, `start_datetime`

### Authentication
JWT-based stateless authentication:
- Access token: 1 hour
- Refresh token: 24 hours
- Middleware: Validates token on each request

### Pagination
Default: 20 items per page
Customizable via `?page=X&limit=Y`

### Filtering
Advanced filtering on list endpoints:
```
/api/v1/facilities/?city=NYC&status=ACTIVE&min_rating=4.0
/api/v1/bookings/?status=PAID&facility__city=NYC
/api/v1/timeslots/?facility_id=X&date=2026-04-10&available_only=true
```

### Rate Limiting
- Anonymous: 100 requests/hour
- Authenticated: 1000 requests/hour
- Configurable in settings.py

---

## What's Next (Phase 2+)

- [ ] Redis caching for facility searches
- [ ] Elasticsearch for advanced search
- [ ] Celery for async email notifications
- [ ] Real-time availability updates (WebSockets)
- [ ] Payment gateway integration (Stripe/Razorpay)
- [ ] Analytics and reporting
- [ ] Admin dashboard
- [ ] Mobile app (React Native)
- [ ] AI recommendations engine

---

## Development Tips

### Access Django Admin
```
http://localhost:8000/admin
Username: (superuser you created)
Password: (password you set)
```

### Run Tests
```bash
python manage.py test
```

### Database Queries
```bash
python manage.py dbshell
```

### Create Migrations After Model Changes
```bash
python manage.py makemigrations
python manage.py migrate
```

### Shell Access
```bash
python manage.py shell
```

---

## Troubleshooting

### MySQL Connection Error
```
Error: Access denied for user 'sportsbook_user'
→ Check DB_USER and DB_PASSWORD in .env
```

### Migration Errors
```
python manage.py migrate --fake-initial  # If initial migration fails
```

### Port Already in Use
```
python manage.py runserver 8001  # Use different port
```

---

## Learning Outcomes from Phase 1

✅ Understand Django ORM and model relationships  
✅ Build production-grade REST APIs  
✅ Implement JWT authentication  
✅ Database schema design and optimization  
✅ API versioning and pagination  
✅ Filtering, searching, and ordering  
✅ Status codes and error handling  
✅ Proper HTTP verbs usage (GET, POST, PUT, DELETE)  
✅ Permission and authentication classes  
✅ Serializer patterns and nested relationships  

---

##Deploy (Future reference)

Production checklist:
- [ ] Set `DEBUG=False`
- [ ] Use strong `SECRET_KEY`
- [ ] Configure allowed hosts
- [ ] Use environment-specific settings
- [ ] Enable SSL/HTTPS
- [ ] Set up database backups
- [ ] Configure logging
- [ ] Use production WSGI server (Gunicorn)
- [ ] Use reverse proxy (Nginx)
- [ ] Set up monitoring (Sentry, DataDog)

---

## Contributing

See `.instructions.md` for coding standards and conventions.

---

## License

MIT License

---

## Support

For questions or issues, refer to Django and DRF documentation:
- Django Docs: https://docs.djangoproject.com/
- DRF Docs: https://www.django-rest-framework.org/
