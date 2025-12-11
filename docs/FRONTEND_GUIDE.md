# Frontend Integration Guide for Family Medical History API

## Quick Start

### 1. API Configuration

Create an API service file in your frontend project:

```javascript
// src/services/api.js
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add auth token to requests
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Handle token refresh
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;
        
        if (error.response?.status === 401 && !originalRequest._retry) {
            originalRequest._retry = true;
            
            try {
                const refreshToken = localStorage.getItem('refresh_token');
                const response = await api.post('/auth/token/refresh/', {
                    refresh: refreshToken
                });
                
                localStorage.setItem('access_token', response.data.access);
                api.defaults.headers.common['Authorization'] = `Bearer ${response.data.access}`;
                
                return api(originalRequest);
            } catch (refreshError) {
                // Redirect to login
                window.location.href = '/login';
                return Promise.reject(refreshError);
            }
        }
        
        return Promise.reject(error);
    }
);

export default api;
```

### 2. Authentication Service

```javascript
// src/services/auth.js
import api from './api';

export const authService = {
    async register(userData) {
        const response = await api.post('/auth/register/', userData);
        if (response.data.access) {
            localStorage.setItem('access_token', response.data.access);
            localStorage.setItem('refresh_token', response.data.refresh);
        }
        return response.data;
    },
    
    async login(username, password) {
        const response = await api.post('/auth/login/', { username, password });
        if (response.data.access) {
            localStorage.setItem('access_token', response.data.access);
            localStorage.setItem('refresh_token', response.data.refresh);
        }
        return response.data;
    },
    
    async logout() {
        const refreshToken = localStorage.getItem('refresh_token');
        try {
            await api.post('/auth/logout/', { refresh: refreshToken });
        } catch (error) {
            console.error('Logout error:', error);
        }
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    },
    
    async getCurrentUser() {
        const response = await api.get('/auth/profile/');
        return response.data;
    },
    
    isAuthenticated() {
        return !!localStorage.getItem('access_token');
    }
};
```

### 3. Patient Service

```javascript
// src/services/patients.js
import api from './api';

export const patientService = {
    async getAll(params = {}) {
        const response = await api.get('/patients/', { params });
        return response.data;
    },
    
    async getById(id) {
        const response = await api.get(`/patients/${id}/`);
        return response.data;
    },
    
    async getMyProfile() {
        const response = await api.get('/patients/me/');
        return response.data;
    },
    
    async create(data) {
        const response = await api.post('/patients/', data);
        return response.data;
    },
    
    async update(id, data) {
        const response = await api.patch(`/patients/${id}/`, data);
        return response.data;
    },
    
    async updateMyProfile(data) {
        const response = await api.patch('/patients/me/', data);
        return response.data;
    },
    
    async delete(id) {
        const response = await api.delete(`/patients/${id}/`);
        return response.data;
    },
    
    async getStatistics() {
        const response = await api.get('/patients/statistics/');
        return response.data;
    },
    
    async search(query) {
        const response = await api.get('/patients/search/', { params: query });
        return response.data;
    }
};
```

### 4. Medical Records Services

```javascript
// src/services/medical.js
import api from './api';

// Disease Service
export const diseaseService = {
    async getAll(params = {}) {
        const response = await api.get('/diseases/', { params });
        return response.data;
    },
    
    async create(data) {
        const response = await api.post('/diseases/', data);
        return response.data;
    },
    
    async update(id, data) {
        const response = await api.patch(`/diseases/${id}/`, data);
        return response.data;
    },
    
    async getStatistics() {
        const response = await api.get('/diseases/statistics/');
        return response.data;
    },
    
    async getHereditary() {
        const response = await api.get('/diseases/hereditary/');
        return response.data;
    }
};

// Medication Service
export const medicationService = {
    async getAll(params = {}) {
        const response = await api.get('/medications/', { params });
        return response.data;
    },
    
    async create(data) {
        const response = await api.post('/medications/', data);
        return response.data;
    },
    
    async getCostAnalysis() {
        const response = await api.get('/medications/cost_analysis/');
        return response.data;
    }
};

// Allergy Service
export const allergyService = {
    async getAll(params = {}) {
        const response = await api.get('/allergies/', { params });
        return response.data;
    },
    
    async create(data) {
        const response = await api.post('/allergies/', data);
        return response.data;
    },
    
    async getSeasonal() {
        const response = await api.get('/allergies/seasonal/');
        return response.data;
    }
};

// Appointment Service
export const appointmentService = {
    async getAll(params = {}) {
        const response = await api.get('/appointments/', { params });
        return response.data;
    },
    
    async create(data) {
        const response = await api.post('/appointments/', data);
        return response.data;
    },
    
    async getUpcoming() {
        const response = await api.get('/appointments/upcoming/');
        return response.data;
    },
    
    async getToday() {
        const response = await api.get('/appointments/today/');
        return response.data;
    },
    
    async getCalendar(month, year) {
        const response = await api.get('/appointments/calendar/', {
            params: { month, year }
        });
        return response.data;
    }
};

// Operation Service
export const operationService = {
    async getAll(params = {}) {
        const response = await api.get('/operations/', { params });
        return response.data;
    },
    
    async create(data) {
        const response = await api.post('/operations/', data);
        return response.data;
    },
    
    async getCostAnalysis() {
        const response = await api.get('/operations/cost_analysis/');
        return response.data;
    }
};
```

## React Components Examples

### Login Component

```jsx
// src/components/auth/Login.jsx
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '../../services/auth';

const Login = () => {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        username: '',
        password: ''
    });
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);
        
        try {
            const response = await authService.login(
                formData.username,
                formData.password
            );
            navigate('/dashboard');
        } catch (err) {
            setError(err.response?.data?.error || 'Login failed');
        } finally {
            setLoading(false);
        }
    };
    
    return (
        <div className="login-container">
            <h2>Login</h2>
            {error && <div className="error">{error}</div>}
            
            <form onSubmit={handleSubmit}>
                <input
                    type="text"
                    placeholder="Username"
                    value={formData.username}
                    onChange={(e) => setFormData({
                        ...formData,
                        username: e.target.value
                    })}
                    required
                />
                
                <input
                    type="password"
                    placeholder="Password"
                    value={formData.password}
                    onChange={(e) => setFormData({
                        ...formData,
                        password: e.target.value
                    })}
                    required
                />
                
                <button type="submit" disabled={loading}>
                    {loading ? 'Logging in...' : 'Login'}
                </button>
            </form>
        </div>
    );
};

export default Login;
```

### Patient Dashboard Component

```jsx
// src/components/patients/PatientDashboard.jsx
import React, { useState, useEffect } from 'react';
import { patientService } from '../../services/patients';
import { diseaseService, medicationService } from '../../services/medical';

const PatientDashboard = () => {
    const [profile, setProfile] = useState(null);
    const [diseases, setDiseases] = useState([]);
    const [medications, setMedications] = useState([]);
    const [loading, setLoading] = useState(true);
    
    useEffect(() => {
        loadPatientData();
    }, []);
    
    const loadPatientData = async () => {
        try {
            const [profileData, diseasesData, medicationsData] = await Promise.all([
                patientService.getMyProfile(),
                diseaseService.getAll({ my_records: true }),
                medicationService.getAll({ my_records: true })
            ]);
            
            setProfile(profileData);
            setDiseases(diseasesData.results || []);
            setMedications(medicationsData.results || []);
        } catch (error) {
            console.error('Error loading patient data:', error);
        } finally {
            setLoading(false);
        }
    };
    
    if (loading) return <div>Loading...</div>;
    
    return (
        <div className="patient-dashboard">
            <h1>Welcome, {profile?.full_name}</h1>
            
            <div className="dashboard-grid">
                <div className="card">
                    <h2>Profile Information</h2>
                    <p>Phone: {profile?.phone_number}</p>
                    <p>Date of Birth: {profile?.date_of_birth}</p>
                    <p>City: {profile?.current_city}</p>
                    <p>Gender: {profile?.gender === 'M' ? 'Male' : 'Female'}</p>
                </div>
                
                <div className="card">
                    <h2>Medical Summary</h2>
                    <p>Active Diseases: {diseases.length}</p>
                    <p>Current Medications: {medications.length}</p>
                    <p>Total Medical Cost: ${
                        medications.reduce((sum, med) => 
                            sum + parseFloat(med.medication_costs || 0), 0
                        ).toFixed(2)
                    }</p>
                </div>
                
                <div className="card">
                    <h2>Recent Diseases</h2>
                    <ul>
                        {diseases.slice(0, 5).map(disease => (
                            <li key={disease.id}>
                                {disease.disease} 
                                {disease.hereditary === 'y' && 
                                    <span className="badge">Hereditary</span>
                                }
                            </li>
                        ))}
                    </ul>
                </div>
                
                <div className="card">
                    <h2>Current Medications</h2>
                    <ul>
                        {medications.slice(0, 5).map(med => (
                            <li key={med.id}>
                                {med.medication_name} - ${med.medication_costs}
                            </li>
                        ))}
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default PatientDashboard;
```

### Add Disease Form

```jsx
// src/components/medical/AddDiseaseForm.jsx
import React, { useState, useEffect } from 'react';
import { diseaseService } from '../../services/medical';
import { medicationService } from '../../services/medical';
import { patientService } from '../../services/patients';

const AddDiseaseForm = ({ patientId, onSuccess }) => {
    const [formData, setFormData] = useState({
        patient_id: patientId || '',
        disease: '',
        hereditary: 'n',
        disease_start_date: '',
        medication_ids: []
    });
    
    const [medications, setMedications] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    
    useEffect(() => {
        loadMedications();
    }, []);
    
    const loadMedications = async () => {
        try {
            const data = await medicationService.getAll();
            setMedications(data.results || []);
        } catch (error) {
            console.error('Error loading medications:', error);
        }
    };
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);
        
        try {
            const response = await diseaseService.create(formData);
            if (onSuccess) {
                onSuccess(response);
            }
            // Reset form
            setFormData({
                patient_id: patientId || '',
                disease: '',
                hereditary: 'n',
                disease_start_date: '',
                medication_ids: []
            });
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to add disease');
        } finally {
            setLoading(false);
        }
    };
    
    return (
        <form onSubmit={handleSubmit} className="disease-form">
            <h3>Add New Disease</h3>
            
            {error && <div className="error">{error}</div>}
            
            <input
                type="text"
                placeholder="Disease Name"
                value={formData.disease}
                onChange={(e) => setFormData({...formData, disease: e.target.value})}
                required
            />
            
            <select
                value={formData.hereditary}
                onChange={(e) => setFormData({...formData, hereditary: e.target.value})}
            >
                <option value="n">Not Hereditary</option>
                <option value="y">Hereditary</option>
            </select>
            
            <input
                type="date"
                value={formData.disease_start_date}
                onChange={(e) => setFormData({
                    ...formData, 
                    disease_start_date: e.target.value
                })}
                required
            />
            
            <div className="medication-select">
                <label>Related Medications:</label>
                <select
                    multiple
                    value={formData.medication_ids}
                    onChange={(e) => {
                        const selected = Array.from(e.target.selectedOptions)
                            .map(option => parseInt(option.value));
                        setFormData({...formData, medication_ids: selected});
                    }}
                >
                    {medications.map(med => (
                        <option key={med.id} value={med.id}>
                            {med.medication_name}
                        </option>
                    ))}
                </select>
            </div>
            
            <button type="submit" disabled={loading}>
                {loading ? 'Adding...' : 'Add Disease'}
            </button>
        </form>
    );
};

export default AddDiseaseForm;
```

## State Management with Context API

```jsx
// src/contexts/AuthContext.jsx
import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/auth';

const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    
    useEffect(() => {
        checkAuth();
    }, []);
    
    const checkAuth = async () => {
        if (authService.isAuthenticated()) {
            try {
                const userData = await authService.getCurrentUser();
                setUser(userData);
            } catch (error) {
                console.error('Auth check failed:', error);
            }
        }
        setLoading(false);
    };
    
    const login = async (username, password) => {
        const response = await authService.login(username, password);
        setUser(response.user);
        return response;
    };
    
    const logout = async () => {
        await authService.logout();
        setUser(null);
    };
    
    const value = {
        user,
        login,
        logout,
        loading,
        isAuthenticated: !!user
    };
    
    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
};
```

## Error Handling

```javascript
// src/utils/errorHandler.js
export const handleApiError = (error) => {
    if (error.response) {
        // Server responded with error
        const { status, data } = error.response;
        
        switch (status) {
            case 400:
                return {
                    type: 'validation',
                    message: 'Validation error',
                    errors: data.errors || data
                };
            case 401:
                return {
                    type: 'auth',
                    message: 'Authentication required'
                };
            case 403:
                return {
                    type: 'permission',
                    message: 'Permission denied'
                };
            case 404:
                return {
                    type: 'not_found',
                    message: 'Resource not found'
                };
            case 500:
                return {
                    type: 'server',
                    message: 'Server error occurred'
                };
            default:
                return {
                    type: 'unknown',
                    message: data.error || 'An error occurred'
                };
        }
    } else if (error.request) {
        return {
            type: 'network',
            message: 'Network error - check your connection'
        };
    } else {
        return {
            type: 'client',
            message: error.message || 'An unexpected error occurred'
        };
    }
};
```

## Custom Hooks

```javascript
// src/hooks/useApi.js
import { useState, useEffect } from 'react';

export const useApi = (apiCall, dependencies = []) => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    
    useEffect(() => {
        const fetchData = async () => {
            try {
                setLoading(true);
                const result = await apiCall();
                setData(result);
            } catch (err) {
                setError(err);
            } finally {
                setLoading(false);
            }
        };
        
        fetchData();
    }, dependencies);
    
    return { data, loading, error };
};

// Usage example:
// const { data, loading, error } = useApi(() => patientService.getAll(), []);
```

## Environment Setup

Create a `.env` file in your React project:

```env
REACT_APP_API_URL=http://127.0.0.1:8000/api
REACT_APP_TOKEN_REFRESH_INTERVAL=300000
```

## CORS Configuration

The backend is configured to accept requests from:
- http://localhost:3000 (React)
- http://localhost:5173 (Vite)

For other ports or domains, update the backend `.env` file.

## Testing

```javascript
// src/services/__tests__/auth.test.js
import { authService } from '../auth';

describe('Auth Service', () => {
    test('should login successfully', async () => {
        const response = await authService.login('testuser', 'password123');
        expect(response.access).toBeDefined();
        expect(response.refresh).toBeDefined();
        expect(response.user).toBeDefined();
    });
    
    test('should handle login error', async () => {
        await expect(
            authService.login('invalid', 'wrong')
        ).rejects.toThrow();
    });
});
```

## Deployment Checklist

- [ ] Update API_URL in environment variables
- [ ] Enable HTTPS
- [ ] Configure proper CORS origins
- [ ] Implement request retry logic
- [ ] Add loading states to all components
- [ ] Handle offline mode
- [ ] Add error boundaries
- [ ] Implement token refresh before expiry
- [ ] Add request/response logging (development only)
- [ ] Optimize bundle size

## Support

For API issues, check:
1. Network tab in browser DevTools
2. Console for JavaScript errors
3. API response status codes
4. JWT token expiration
5. CORS configuration

Backend server runs on: http://127.0.0.1:8000/
API base URL: http://127.0.0.1:8000/api/
