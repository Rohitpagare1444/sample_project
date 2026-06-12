# Custom UserManager - Superuser Auto-Role Assignment

## Overview
The custom `UserManager` in `users/models.py` automatically assigns the **"Admin"** role to any superuser created through Django's user creation methods.

## Implementation Details

### What's New
**File**: `users/models.py`

1. **Custom UserManager Class** (lines 10-59)
   - Inherits from Django's `BaseUserManager`
   - Overrides `create_superuser()` method
   - Automatically creates/assigns "ADMIN" role

2. **User Model Integration** (line 128)
   - Added: `objects = UserManager()`
   - Replaces default manager with custom implementation

---

## Usage

### Method 1: Using Django Management Command
```powershell
python manage.py createsuperuser
```

When prompted, provide:
- Email: `admin@example.com`
- Password: `your_secure_password`

**Automatic Actions**:
✓ Role "ADMIN" is automatically created (if not exists)
✓ Superuser is assigned the "ADMIN" role
✓ `is_staff=True` and `is_superuser=True` are set

---

### Method 2: Using Django Shell
```powershell
python manage.py shell
```

```python
from django.contrib.auth import get_user_model
User = get_user_model()

# Create superuser programmatically
admin_user = User.objects.create_superuser(
    email='admin@example.com',
    password='secure_password123'
)

# Verify role assignment
print(f"User: {admin_user.email}")
print(f"Role: {admin_user.role.name}")  # Output: Role: ADMIN
print(f"Is Staff: {admin_user.is_staff}")  # Output: Is Staff: True
print(f"Is Superuser: {admin_user.is_superuser}")  # Output: Is Superuser: True
```

---

### Method 3: Programmatic in Python Code
```python
from users.models import User

# Anywhere in your code
superuser = User.objects.create_superuser(
    email='superadmin@example.com',
    password='complex_password_here'
)

print(f"✓ Superuser created with role: {superuser.role.name}")
```

---

## What Happens Behind the Scenes

### Step-by-Step Execution

1. **Role Lookup/Creation**
   ```python
   admin_role, _ = Role.objects.get_or_create(
       name='ADMIN',
       defaults={
           'description': 'Administrator with full system access',
           'is_active': True
       }
   )
   ```
   - Gets existing "ADMIN" role or creates it if missing

2. **Superuser Flags Set**
   ```python
   extra_fields.setdefault('is_staff', True)
   extra_fields.setdefault('is_superuser', True)
   extra_fields.setdefault('is_active', True)
   extra_fields.setdefault('role', admin_role)
   ```
   - Sets all required superuser flags
   - Assigns the admin_role to the user

3. **Validation**
   ```python
   if not email:
       raise ValueError('Email address is required...')
   if not password:
       raise ValueError('Password is required...')
   ```
   - Ensures email and password are provided

4. **User Creation & Save**
   ```python
   user = self.model(email=email, **extra_fields)
   user.set_password(password)  # Hashes the password
   user.save(using=self._db)
   ```
   - Creates user instance
   - Hashes password securely
   - Saves to database

---

## Key Features

✅ **Automatic Role Assignment**: Admin role is always assigned  
✅ **Role Auto-Creation**: "ADMIN" role is created automatically if missing  
✅ **Email Normalization**: Email is normalized before saving  
✅ **Password Hashing**: Password is properly hashed via `set_password()`  
✅ **Idempotent**: Can be called multiple times safely  
✅ **Error Handling**: Validates required fields before creation  
✅ **Multi-Database Support**: Uses `using=self._db` for multi-DB setups  

---

## Attributes Set Automatically

| Field | Value | Purpose |
|-------|-------|---------|
| `role` | ADMIN Role instance | Full system access |
| `is_staff` | True | Can access Django admin |
| `is_superuser` | True | Has all permissions |
| `is_active` | True | Account is active |
| `username` | Auto-generated from email | Unique identifier |

---

## Error Handling

The method validates and raises `ValueError` for:

```python
# Missing email
# Raises: ValueError: Email address is required for superuser creation.

# Missing password
# Raises: ValueError: Password is required for superuser creation.
```

---

## Example Workflow

```python
# Create first superuser (ADMIN role will be auto-created)
admin1 = User.objects.create_superuser(
    email='admin@company.com',
    password='secure_pwd'
)
# Result: admin1.role.name == 'ADMIN' ✓

# Create second superuser (existing ADMIN role is reused)
admin2 = User.objects.create_superuser(
    email='superadmin@company.com',
    password='another_pwd'
)
# Result: admin2.role.name == 'ADMIN' ✓
# Note: Only one ADMIN role exists in database

# Check role assignment
print(f"Admin 1 role: {admin1.role.name}")  # Output: ADMIN
print(f"Admin 2 role: {admin2.role.name}")  # Output: ADMIN
```

---

## Integration with Existing Code

This implementation:
- ✅ Doesn't break existing `User.objects.create()` calls
- ✅ Only affects superuser creation via `create_superuser()`
- ✅ Maintains all Django auth functionality
- ✅ Works with custom user managers
- ✅ Compatible with Django admin and signals

---

## Testing Command

Verify the implementation works:

```powershell
python manage.py shell
```

```python
from django.contrib.auth import get_user_model
User = get_user_model()
from users.models import Role

# Test superuser creation
admin = User.objects.create_superuser(
    email='test_admin@example.com',
    password='TestPass123!'
)

# Verify all attributes
assert admin.email == 'test_admin@example.com'
assert admin.is_staff == True
assert admin.is_superuser == True
assert admin.is_active == True
assert admin.role.name == 'ADMIN'

print("✓ All assertions passed!")
print(f"✓ Superuser created: {admin.email}")
print(f"✓ Role assigned: {admin.role.name}")
```

---

## Database Changes Required

✅ **No new migrations needed** - Only logic changes, no model schema changes

The implementation uses existing fields:
- `role` (FK to Role model) - already exists
- `is_staff` - Django default
- `is_superuser` - Django default
- `is_active` - already exists
- `email` - already exists

---

## Summary

The custom `UserManager.create_superuser()` method ensures that every superuser automatically gets the **"Admin"** role assigned, streamlining user management and enforcing role consistency across the system.

**File**: [users/models.py](users/models.py#L10-L59)
