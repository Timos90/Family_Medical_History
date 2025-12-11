# Project Structure Guide

## 🏗️ Clean Architecture Overview

The Family Medical History backend follows a clean, organized structure optimized for API development and maintainability.

## 📁 Directory Structure

```
Family_Medical_History/
│
├── apps/                       # All Django applications
│   ├── core/                  # Shared utilities and base classes
│   │   ├── abstracts/         # Abstract models (CreatedModified, etc.)
│   │   └── api_viewsets.py   # Base ViewSet classes for API
│   │
│   ├── User/                  # Authentication & user management
│   ├── Patient/               # Patient profiles and management
│   ├── Disease/               # Disease tracking
│   ├── Medication/            # Medication management
│   ├── Allergy/              # Allergy tracking
│   ├── Appointment/          # Appointment scheduling
│   ├── Operation/            # Surgical operations
│   └── main/                 # Main app (legacy templates)
│
├── config/                    # Project configuration
│   ├── settings/             # Environment-specific settings
│   │   ├── base.py          # Common settings
│   │   ├── dev.py           # Development settings
│   │   └── prod.py          # Production settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration
│
├── docs/                     # Documentation
│   ├── API_DOCUMENTATION.md # Complete API reference
│   ├── FRONTEND_GUIDE.md    # Frontend integration guide
│   └── PROJECT_STRUCTURE.md # This file
│
├── requirements/             # Dependencies by environment
│   ├── base.txt             # Common dependencies
│   ├── dev.txt              # Development dependencies
│   └── prod.txt             # Production dependencies
│
├── static/                   # Static files (CSS, images)
├── .env                      # Environment variables (not in git)
├── db.sqlite3               # SQLite database (development)
├── manage.py                # Django management script
├── Makefile                 # Shortcuts for common commands
└── README.md                # Project overview

```

## 🔧 App Structure Pattern

Each app follows a consistent structure:

```
AppName/
├── models/                  # Data models (if complex)
│   └── model_name.py       # Individual model files
├── migrations/              # Database migrations
├── admin.py                # Django admin configuration
├── api_urls.py             # API URL patterns
├── api_views.py            # API ViewSets and views
├── serializers.py          # DRF serializers
├── models.py               # Simple models or imports
├── views.py                # Template views (legacy)
├── urls.py                 # Template URLs (if needed)
├── apps.py                 # App configuration
└── tests.py                # Unit tests
```

## 🎯 Key Design Decisions

### 1. **API-First Architecture**
- Separate `api_views.py` and `api_urls.py` for API logic
- Legacy template views kept but deprecated
- All new development focuses on REST API

### 2. **Clean Separation**
- Models in `models/` folder when complex
- API logic separate from template logic
- Base classes in `core/` app

### 3. **Documentation Organization**
- All documentation in `docs/` folder
- Clear separation between API docs and guides
- README.md as the main entry point

### 4. **Environment Management**
- Settings split by environment (base/dev/prod)
- Requirements split by environment
- `.env` file for sensitive configuration

## 📋 File Naming Conventions

- **Python files**: `snake_case.py`
- **Classes**: `PascalCase`
- **API endpoints**: `/api/resource-name/`
- **URLs**: `kebab-case`
- **Documentation**: `UPPERCASE_UNDERSCORE.md`

## 🔄 Common Patterns

### API ViewSet Pattern
```python
# api_views.py
class ResourceViewSet(PatientFilteredViewSet):
    queryset = Model.objects.all()
    serializer_class = ModelSerializer
    # Custom actions...
```

### Serializer Pattern
```python
# serializers.py
class ModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Model
        fields = '__all__'
```

### URL Pattern
```python
# api_urls.py
router = DefaultRouter()
router.register(r'', ViewSet, basename='name')
urlpatterns = router.urls
```

## 🚀 Quick Commands

Using the Makefile:

```bash
make dev-install    # Install development dependencies
make migrations     # Create migrations
make migrate        # Apply migrations
make runserver      # Start development server
make test          # Run tests
```

## 🔍 Where to Find Things

| What | Where |
|------|-------|
| API endpoints | `apps/*/api_views.py` |
| Data models | `apps/*/models/` or `apps/*/models.py` |
| Serializers | `apps/*/serializers.py` |
| Authentication | `apps/User/` |
| Base classes | `apps/core/` |
| Settings | `config/settings/` |
| Documentation | `docs/` |
| Static files | `static/` |

## 📝 Adding New Features

### To add a new API endpoint:
1. Create/update serializer in `serializers.py`
2. Create/update ViewSet in `api_views.py`
3. Register in `api_urls.py`
4. Update documentation

### To add a new model:
1. Create model in `models/` or `models.py`
2. Create admin in `admin.py`
3. Create serializer in `serializers.py`
4. Run `make migrations` and `make migrate`

## ✅ Cleanup Performed

The following cleanup was done to achieve this structure:
1. ✅ Removed duplicate `serializer.py` files (kept `serializers.py`)
2. ✅ Consolidated Patient app views
3. ✅ Removed unused `serializer/` directories
4. ✅ Removed redundant `config/prod/` folder
5. ✅ Organized documentation into `docs/` folder
6. ✅ Consolidated README files
7. ✅ Removed outdated installation notes

## 🎯 Benefits of This Structure

1. **Clear Organization**: Easy to locate any component
2. **Scalability**: Easy to add new apps and features
3. **Maintainability**: Consistent patterns across apps
4. **API-Ready**: Optimized for REST API development
5. **Documentation**: Well-documented and organized
6. **Environment Management**: Clear separation of dev/prod settings

This structure ensures the backend is clean, professional, and ready for production deployment.
