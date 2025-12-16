import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  signUp: async (email: string, password: string) => {
    const response = await apiClient.post('/auth/signup', { email, password });
    return response.data;
  },
  signIn: async (email: string, password: string) => {
    const response = await apiClient.post('/auth/signin', { email, password });
    return response.data;
  },
  getMe: async () => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },
};

// Partners API
export const partnersApi = {
  create: async (data: { name: string; email: string; phone?: string; company?: string }) => {
    const response = await apiClient.post('/partners/', data);
    return response.data;
  },
  getMe: async () => {
    const response = await apiClient.get('/partners/me');
    return response.data;
  },
};

// Entities API
export const entitiesApi = {
  getAll: async () => {
    const response = await apiClient.get('/entities/');
    return response.data;
  },
  create: async (data: { entity_name: string; registration_number: string }) => {
    const response = await apiClient.post('/entities/', data);
    return response.data;
  },
};

// Feature Suggestions API
export const featureSuggestionsApi = {
  getAll: async () => {
    const response = await apiClient.get('/feature-suggestions/');
    return response.data;
  },
  create: async (data: { title: string; description?: string }) => {
    const response = await apiClient.post('/feature-suggestions/', data);
    return response.data;
  },
  delete: async (suggestionId: number) => {
    const response = await apiClient.delete(`/feature-suggestions/${suggestionId}`);
    return response.data;
  },
  vote: async (suggestionId: number, voteType: 'up' | 'down') => {
    const response = await apiClient.post(`/feature-suggestions/${suggestionId}/vote`, {
      vote_type: voteType,
    });
    return response.data;
  },
  removeVote: async (suggestionId: number) => {
    const response = await apiClient.delete(`/feature-suggestions/${suggestionId}/vote`);
    return response.data;
  },
};

