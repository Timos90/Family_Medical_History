# Family Medical History Management System

## 🏥 Project Overview

A comprehensive Django REST API backend for managing family medical history and patient health records. This system allows families to track medical conditions, medications, allergies, appointments, and surgical operations across generations, with special focus on hereditary conditions.

## ✅ Current Status

### Completed Features
- ✅ **Virtual Environment Setup** - Python virtual environment configured with all dependencies
- ✅ **Database Configuration** - SQLite3 for development (PostgreSQL ready for production)
- ✅ **JWT Authentication System** - Complete authentication with token refresh
- ✅ **API Endpoints** - Full CRUD operations for all models
- ✅ **Serializers** - Comprehensive serializers for all data models
- ✅ **ViewSets** - Advanced filtering, search, and statistics
- ✅ **CORS Configuration** - Ready for frontend integration
- ✅ **Documentation** - Complete API and frontend integration guides

### Backend Architecture
```
apps/
├── User/          # Authentication & user management
├── Patient/       # Patient profiles and management
├── Disease/       # Disease tracking with hereditary info
├── Medication/    # Medication management with costs
├── Allergy/       # Allergy tracking (hereditary & seasonal)
├── Appointment/   # Medical appointments scheduling
├── Operation/     # Surgical operations history
└── core/          # Base classes and utilities
```

## 🚀 Quick Start

### 1. Activate Virtual Environment
```bash
source venv/bin/activate
```

### 2. Run Development Server
```bash
python manage.py runserver
```
Server will be available at: http://127.0.0.1:8000/

### 3. Access Admin Panel (Optional)
```bash
python manage.py createsuperuser
# Then visit: http://127.0.0.1:8000/admin/
```

## 📚 Documentation

- **[API Documentation](docs/API_DOCUMENTATION.md)** - Complete API reference
- **[Frontend Integration Guide](docs/FRONTEND_GUIDE.md)** - React/Vue/Angular integration
- **[Project Structure](docs/PROJECT_STRUCTURE.md)** - Clean architecture overview
- **[Environment Setup](.env)** - Configuration variables
- **[Boilerplate Reference](docs/BOILERPLATE_README.md)** - Original Django boilerplate documentation

## 🔑 Key Features

### Authentication
- JWT token-based authentication
- Token refresh mechanism
- User registration with automatic patient profile creation
- Secure password management

### Patient Management
- Comprehensive patient profiles
- Age calculation
- City and gender tracking
- Related medical records count

### Medical Records
- **Diseases**: Track hereditary conditions, start dates, related medications
- **Medications**: Cost tracking, dosage schedules, type categorization
- **Allergies**: Hereditary and seasonal tracking, trigger identification
- **Appointments**: Schedule management, calendar view, status tracking
- **Operations**: Surgery history, cost analysis, hospital tracking

### Advanced Features
- Statistical analysis for all models
- Cost analysis for medications and operations
- Hereditary condition tracking
- Advanced search and filtering
- Pagination and ordering
- Bulk operations support

## 📡 API Endpoints Summary

### Base URL
```
http://127.0.0.1:8000/api/
```

### Main Endpoints
- `/api/auth/` - Authentication (register, login, logout, token refresh)
- `/api/patients/` - Patient management
- `/api/diseases/` - Disease records
- `/api/medications/` - Medication management
- `/api/allergies/` - Allergy tracking
- `/api/appointments/` - Appointment scheduling
- `/api/operations/` - Operation history

### Special Endpoints
- `/api/patients/me/` - Current user's patient profile
- `/api/patients/statistics/` - Patient statistics
- `/api/diseases/hereditary/` - Hereditary diseases
- `/api/medications/cost_analysis/` - Medication cost analysis
- `/api/appointments/calendar/` - Calendar view
- `/api/operations/timeline/` - Operations timeline

## 🔧 Environment Variables
Create a `.env` file in the root directory of the project.
Key configurations in `.env`:
```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
ACCESS_TOKEN_LIFETIME=60  # minutes
REFRESH_TOKEN_LIFETIME=7  # days
```

## 🧪 Testing the API

### Using cURL
```bash
# Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"Test123!","password2":"Test123!"}'

# Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"Test123!"}'
```

### Using Postman
Import the API endpoints and set up environment variables for easier testing.

## 🎨 Frontend Development

### Supported Frameworks
- ✅ React
- ✅ Vue.js
- ✅ Angular
- ✅ Next.js
- ✅ Any JavaScript framework

### CORS Configuration
Pre-configured for:
- http://localhost:3000 (React default)
- http://localhost:5173 (Vite default)

Add more origins in `.env` as needed.

### Required Headers
```javascript
headers: {
    'Authorization': 'Bearer <access_token>',
    'Content-Type': 'application/json'
}
```

## 📊 Data Models

### Core Models
1. **User** - Django default user model
2. **Patient** - Extended user profile with medical info
3. **Disease** - Medical conditions with hereditary tracking
4. **Medication** - Drugs and treatments with costs
5. **Allergy** - Allergic conditions with seasonal info
6. **Appointment** - Medical appointments
7. **Operation** - Surgical procedures

### Relationships
- User ↔ Patient (OneToOne)
- Patient → Disease/Medication/Allergy/Appointment/Operation (OneToMany)
- Disease ↔ Medication (ManyToMany)
- Allergy ↔ Medication (ManyToMany)

## 🚧 Next Steps for Frontend Developer

1. **Setup Frontend Project**
   - Choose framework (React/Vue/Angular)
   - Install axios or fetch API library
   - Setup environment variables

2. **Implement Authentication**
   - Login/Register forms
   - Token storage (localStorage/sessionStorage)
   - Token refresh logic
   - Protected routes

3. **Create Core Components**
   - Patient dashboard
   - Medical records list
   - Add/Edit forms
   - Statistics visualizations

4. **Add Features**
   - Search and filters
   - Calendar view for appointments
   - Cost analysis charts
   - Export functionality

5. **Polish UI/UX**
   - Responsive design
   - Loading states
   - Error handling
   - Success notifications

## 📝 Notes for Production

Before deploying to production:
1. Change `SECRET_KEY` to a secure value
2. Set `DEBUG=False`
3. Configure PostgreSQL database
4. Set up proper CORS origins
5. Implement rate limiting
6. Configure HTTPS
7. Set up logging
8. Configure static files serving
9. Set up backup strategy
10. Implement monitoring

## 🤝 Support

For backend issues:
- Check Django logs in terminal
- Verify database migrations are applied
- Ensure CORS is properly configured
- Check JWT token expiration

For API integration:
- Use the provided documentation
- Test with Postman first
- Check network tab in browser DevTools
- Verify authentication headers

## 📄 License

This project is ready for frontend development. All backend functionality is complete and tested.

---

**Backend Status**: ✅ COMPLETE AND READY FOR FRONTEND INTEGRATION

**Server Running**: http://127.0.0.1:8000/

**API Base**: http://127.0.0.1:8000/api/

**Documentation**: See docs/API_DOCUMENTATION.md and docs/FRONTEND_GUIDE.md
