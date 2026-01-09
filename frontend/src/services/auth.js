import axios from 'axios';
import { jwtDecode } from 'jwt-decode';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class AuthService {
  constructor() {
    this.api = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add interceptor to include token in requests
    this.api.interceptors.request.use(
      (config) => {
        const token = this.getToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );
  }

  // Login user
  async login(email, password) {
    try {
      const response = await this.api.post('/api/v1/auth/login', {
        email,
        password,
      });

      if (response.data.access_token) {
        this.setToken(response.data.access_token);
        this.setUser(response.data.user);
      }

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Register user
  async register(userData) {
    try {
      const response = await this.api.post('/api/v1/auth/register', userData);

      if (response.data.access_token) {
        this.setToken(response.data.access_token);
        this.setUser(response.data.user);
      }

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Google OAuth login
  async googleLogin(code) {
    try {
      const response = await this.api.post('/api/v1/auth/google', { code });

      if (response.data.access_token) {
        this.setToken(response.data.access_token);
        this.setUser(response.data.user);
      }

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Get Google OAuth URL
  getGoogleAuthUrl() {
    return `${API_URL}/api/v1/auth/google/login`;
  }

  // Logout user
  logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/login';
  }

  // Check if user is authenticated
  isAuthenticated() {
    const token = this.getToken();
    if (!token) return false;

    try {
      const decoded = jwtDecode(token);
      const currentTime = Date.now() / 1000;

      if (decoded.exp < currentTime) {
        this.logout();
        return false;
      }

      return true;
    } catch (error) {
      console.error('Error decoding token:', error);
      return false;
    }
  }

  // Get current user
  getCurrentUser() {
    const userStr = localStorage.getItem('user');
    if (userStr) {
      try {
        return JSON.parse(userStr);
      } catch (error) {
        console.error('Error parsing user data:', error);
        return null;
      }
    }
    return null;
  }

  // Get user role
  getUserRole() {
    const user = this.getCurrentUser();
    return user?.role || 'user';
  }

  // Check if user is admin
  isAdmin() {
    return this.getUserRole() === 'admin';
  }

  // Update user profile
  async updateProfile(userData) {
    try {
      const response = await this.api.put('/api/v1/auth/profile', userData);
      
      if (response.data.user) {
        this.setUser(response.data.user);
      }

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Change password
  async changePassword(currentPassword, newPassword) {
    try {
      const response = await this.api.post('/api/v1/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword,
      });

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Forgot password
  async forgotPassword(email) {
    try {
      const response = await this.api.post('/api/v1/auth/forgot-password', {
        email,
      });

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Reset password
  async resetPassword(token, newPassword) {
    try {
      const response = await this.api.post('/api/v1/auth/reset-password', {
        token,
        new_password: newPassword,
      });

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Verify email
  async verifyEmail(token) {
    try {
      const response = await this.api.post('/api/v1/auth/verify-email', {
        token,
      });

      if (response.data.access_token) {
        this.setToken(response.data.access_token);
        this.setUser(response.data.user);
      }

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Refresh token
  async refreshToken() {
    try {
      const response = await this.api.post('/api/v1/auth/refresh');
      
      if (response.data.access_token) {
        this.setToken(response.data.access_token);
      }

      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Helper methods
  setToken(token) {
    localStorage.setItem('token', token);
  }

  getToken() {
    return localStorage.getItem('token');
  }

  setUser(user) {
    localStorage.setItem('user', JSON.stringify(user));
  }

  handleError(error) {
    if (error.response) {
      // Server responded with error
      return {
        message: error.response.data?.detail || 'An error occurred',
        status: error.response.status,
        data: error.response.data,
      };
    } else if (error.request) {
      // Request made but no response
      return {
        message: 'Network error. Please check your connection.',
        status: 0,
      };
    } else {
      // Error setting up request
      return {
        message: error.message || 'An unexpected error occurred',
        status: 0,
      };
    }
  }

  // Token refresh mechanism
  setupTokenRefresh() {
    // Check token every minute
    setInterval(() => {
      if (this.isAuthenticated()) {
        const token = this.getToken();
        const decoded = jwtDecode(token);
        const currentTime = Date.now() / 1000;
        const timeUntilExpiry = decoded.exp - currentTime;

        // Refresh if token expires in less than 5 minutes
        if (timeUntilExpiry < 300 && timeUntilExpiry > 0) {
          this.refreshToken().catch(() => {
            // If refresh fails, logout
            this.logout();
          });
        }
      }
    }, 60000); // Check every minute
  }
}

export default new AuthService();