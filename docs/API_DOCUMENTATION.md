# Family Medical History API Documentation

## Table of Contents
1. [Overview](#overview)
2. [Setup Instructions](#setup-instructions)
3. [Authentication](#authentication)
4. [API Endpoints](#api-endpoints)
5. [Data Models](#data-models)
6. [Usage Examples](#usage-examples)
7. [Frontend Integration Guide](#frontend-integration-guide)

## Overview

The Family Medical History API is a RESTful backend service built with Django REST Framework that manages comprehensive medical records for families. It provides endpoints for managing patients, diseases, medications, allergies, appointments, and surgical operations.

### Key Features
- JWT-based authentication
- Complete CRUD operations for all medical entities
- Advanced filtering and search capabilities
- Statistical analysis endpoints
- Patient-centric data organization
- Support for hereditary condition tracking

### Technology Stack
- **Framework**: Django 5.0
- **API Framework**: Django REST Framework 3.15.2
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite3 (development) / PostgreSQL (production)
- **CORS**: django-cors-headers

## Setup Instructions

### 1. Environment Setup
```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies (already installed)
pip install -r requirements.txt
```

### 2. Environment Variables
The `.env` file contains:
```env
SECRET_KEY=django-insecure-your-secret-key-here-change-in-production
DB_NAME=family_medical_history
DB_USER=postgres
DB_PWD=postgres
DB_HOST=127.0.0.1
DB_PORT=5432
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
ACCESS_TOKEN_LIFETIME=60  # minutes
REFRESH_TOKEN_LIFETIME=7  # days
```

### 3. Database Setup
```bash
# Run migrations (already completed)
python manage.py migrate

# Create superuser (optional, for admin panel)
python manage.py createsuperuser
```

### 4. Run Server
```bash
python manage.py runserver
# Server runs at http://127.0.0.1:8000/
```

## Authentication

### JWT Authentication System

The API uses JWT (JSON Web Tokens) for secure authentication. All endpoints except registration and login require authentication.

### Authentication Endpoints

#### 1. Register New User
```http
POST /api/auth/register/
Content-Type: application/json

{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securePassword123",
    "password2": "securePassword123",
    "first_name": "John",
    "last_name": "Doe"
}
```

**Response:**
```json
{
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "is_active": true,
        "date_joined": "2025-12-11T12:00:00Z"
    },
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "message": "User registered successfully"
}
```

#### 2. Login
```http
POST /api/auth/login/
```

#### 3. Refresh Token
```http
POST /api/auth/token/refresh/
```

#### 4. Logout
```http
POST /api/auth/logout/
Authorization: Bearer <access_token>
```

### Using Authentication
Include the JWT access token in the Authorization header:
```http
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

## API Endpoints

### Base URL
```
http://127.0.0.1:8000/api/
```

### Patient Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/patients/` | List all patients |
| POST | `/patients/` | Create a new patient |
| GET | `/patients/{id}/` | Get patient details |
| PUT | `/patients/{id}/` | Update patient |
| PATCH | `/patients/{id}/` | Partial update |
| DELETE | `/patients/{id}/` | Delete patient |
| GET | `/patients/me/` | Current user's patient profile |
| GET | `/patients/statistics/` | Patient statistics |
| GET | `/patients/search/` | Advanced search |

### Disease Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/diseases/` | List all diseases |
| POST | `/diseases/` | Create a new disease |
| GET | `/diseases/{id}/` | Get disease details |
| PUT | `/diseases/{id}/` | Update disease |
| DELETE | `/diseases/{id}/` | Delete disease |
| GET | `/diseases/statistics/` | Disease statistics |
| GET | `/diseases/hereditary/` | Hereditary diseases |
| GET | `/diseases/{id}/medications/` | Disease medications |

### Medication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/medications/` | List all medications |
| POST | `/medications/` | Create medication |
| GET | `/medications/{id}/` | Get medication details |
| PUT | `/medications/{id}/` | Update medication |
| DELETE | `/medications/{id}/` | Delete medication |
| GET | `/medications/statistics/` | Medication statistics |
| GET | `/medications/cost_analysis/` | Cost analysis |

### Allergy Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/allergies/` | List all allergies |
| POST | `/allergies/` | Create allergy |
| GET | `/allergies/{id}/` | Get allergy details |
| PUT | `/allergies/{id}/` | Update allergy |
| DELETE | `/allergies/{id}/` | Delete allergy |
| GET | `/allergies/statistics/` | Allergy statistics |
| GET | `/allergies/seasonal/` | Seasonal allergies |

### Appointment Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/appointments/` | List appointments |
| POST | `/appointments/` | Create appointment |
| GET | `/appointments/{id}/` | Get appointment |
| PUT | `/appointments/{id}/` | Update appointment |
| DELETE | `/appointments/{id}/` | Delete appointment |
| GET | `/appointments/upcoming/` | Upcoming appointments |
| GET | `/appointments/today/` | Today's appointments |
| GET | `/appointments/calendar/` | Calendar view |

### Operation Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/operations/` | List operations |
| POST | `/operations/` | Create operation |
| GET | `/operations/{id}/` | Get operation |
| PUT | `/operations/{id}/` | Update operation |
| DELETE | `/operations/{id}/` | Delete operation |
| GET | `/operations/statistics/` | Operation statistics |
| GET | `/operations/cost_analysis/` | Cost analysis |

## Data Models

### Patient Model
```json
{
    "id": 1,
    "user": {...},
    "phone_number": "+1234567890",
    "date_of_birth": "1990-01-01",
    "current_city": "Berlin",
    "gender": "M",
    "age": 34,
    "full_name": "John Doe"
}
```

### Disease Model
```json
{
    "id": 1,
    "patient": 1,
    "patient_name": "John Doe",
    "disease": "Diabetes Type 2",
    "hereditary": "y",
    "disease_start_date": "2020-01-15",
    "medications": [1, 2]
}
```

### Medication Model
```json
{
    "id": 1,
    "patient": 1,
    "medication_name": "Metformin",
    "medication_type": "Tablet",
    "medication_costs": "25.50",
    "when_to_use": ["m", "n"]
}
```

### Allergy Model
```json
{
    "id": 1,
    "patient": 1,
    "allergy_type": "Pollen",
    "hereditary": "n",
    "seasonal": "y",
    "which_season": "sp",
    "causes": "Tree and grass pollen"
}
```

### Appointment Model
```json
{
    "id": 1,
    "patient": 1,
    "doctor": "Dr. Smith",
    "appointment_date": "2025-12-20",
    "appointment_time": "14:30:00",
    "appointment_adress": "Medical Center",
    "status": "upcoming"
}
```

### Operation Model
```json
{
    "id": 1,
    "patient": 1,
    "operation": "Appendectomy",
    "doctor_or_hospital": "City Hospital",
    "operation_date": "2023-06-15",
    "operation_costs": "5000.00"
}
```

## Query Parameters

### Common Query Parameters

**Pagination:**
- `page`: Page number
- `page_size`: Items per page (default: 20)

**Searching:**
- `search`: Search term

**Ordering:**
- `ordering`: Field to order by (prefix with `-` for descending)

**Filtering:**
- `patient_id`: Filter by patient
- `start_date`: Filter from date
- `end_date`: Filter until date

### Example Queries

```http
# Search patients by name
GET /api/patients/?search=John

# Get diseases for a specific patient
GET /api/diseases/?patient_id=1&hereditary=y

# Get upcoming appointments
GET /api/appointments/?status=upcoming&ordering=appointment_date

# Cost analysis for medications
GET /api/medications/cost_analysis/?patient_id=1
```

## Response Format

### Success Response
```json
{
    "count": 10,
    "next": "http://localhost:8000/api/patients/?page=2",
    "previous": null,
    "results": [...]
}
```

### Error Response
```json
{
    "error": "Error message",
    "errors": {
        "field": ["Error detail"]
    }
}
```

## Testing

### Using cURL
```bash
# Register user
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"Test123!","password2":"Test123!","first_name":"Test","last_name":"User"}'

# Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"Test123!"}'

# Get patients
curl -X GET http://127.0.0.1:8000/api/patients/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Security Notes

1. **Always use HTTPS in production**
2. **Keep SECRET_KEY secure**
3. **Set DEBUG=False in production**
4. **Configure proper CORS origins**
5. **Implement rate limiting**
6. **Use environment variables for sensitive data**

## Support

For questions or issues with the API, check:
- Django logs: `python manage.py runserver`
- Database connectivity
- CORS configuration
- JWT token expiration

See FRONTEND_GUIDE.md for detailed integration instructions.
