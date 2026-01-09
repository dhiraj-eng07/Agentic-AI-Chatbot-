import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized - redirect to login
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const chatAPI = {
  sendMessage: (data) => api.post('/api/v1/chat/send', data),
  
  getSessions: () => api.get('/api/v1/chat/sessions'),
  
  getSession: (sessionId) => api.get(`/api/v1/chat/sessions/${sessionId}`),
  
  createSession: (data) => api.post('/api/v1/chat/sessions', data),
  
  deleteSession: (sessionId) => api.delete(`/api/v1/chat/sessions/${sessionId}`),
};

export const meetingAPI = {
  getMeetings: (params) => api.get('/api/v1/meetings', { params }),
  
  createMeeting: (data) => api.post('/api/v1/meetings', data),
  
  updateMeeting: (meetingId, data) => api.put(`/api/v1/meetings/${meetingId}`, data),
  
  deleteMeeting: (meetingId) => api.delete(`/api/v1/meetings/${meetingId}`),
  
  summarizeMeeting: (meetingId) => api.post(`/api/v1/meetings/${meetingId}/summarize`),
};

export const taskAPI = {
  getTasks: (params) => api.get('/api/v1/tasks', { params }),
  
  createTask: (data) => api.post('/api/v1/tasks', data),
  
  updateTask: (taskId, data) => api.put(`/api/v1/tasks/${taskId}`, data),
  
  deleteTask: (taskId) => api.delete(`/api/v1/tasks/${taskId}`),
};

export const llmAPI = {
  getProviders: () => api.get('/api/v1/llm-providers'),
  
  setProvider: (provider) => api.post('/api/v1/llm-providers/set', { provider }),
};

export default api;