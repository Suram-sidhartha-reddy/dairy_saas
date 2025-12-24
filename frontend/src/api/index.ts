import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth
export const auth = {
  login: async (username: string, password: string) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    const response = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },
  register: async (data: any) => {
    const response = await api.post('/auth/register', data);
    return response.data;
  },
  getCurrentUser: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

// Buffalos
export const buffalos = {
  getAll: async (status?: string) => {
    const response = await api.get('/buffalos', { params: { status } });
    return response.data;
  },
  getById: async (id: number) => {
    const response = await api.get(`/buffalos/${id}`);
    return response.data;
  },
  create: async (data: any) => {
    const response = await api.post('/buffalos', data);
    return response.data;
  },
  update: async (id: number, data: any) => {
    const response = await api.put(`/buffalos/${id}`, data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/buffalos/${id}`);
  },
  getAnalytics: async (id: number) => {
    const response = await api.get(`/buffalos/${id}/analytics`);
    return response.data;
  },
  getTopPerformers: async (limit = 5) => {
    const response = await api.get('/buffalos/analytics/top-performers', { params: { limit } });
    return response.data;
  },
  getWorstPerformers: async (limit = 5) => {
    const response = await api.get('/buffalos/analytics/worst-performers', { params: { limit } });
    return response.data;
  },
};

// Milk
export const milk = {
  getAll: async (params?: any) => {
    const response = await api.get('/milk', { params });
    return response.data;
  },
  create: async (data: any) => {
    const response = await api.post('/milk', data);
    return response.data;
  },
  update: async (id: number, data: any) => {
    const response = await api.put(`/milk/${id}`, data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/milk/${id}`);
  },
  getToday: async () => {
    const response = await api.get('/milk/today');
    return response.data;
  },
  getDailySummary: async (date?: string) => {
    const response = await api.get('/milk/daily-summary', { params: { target_date: date } });
    return response.data;
  },
  getBuffaloHistory: async (buffaloId: number, days = 30) => {
    const response = await api.get(`/milk/buffalo/${buffaloId}/history`, { params: { days } });
    return response.data;
  },
};

// Customers
export const customers = {
  getAll: async (isActive?: boolean) => {
    const response = await api.get('/customers', { params: { is_active: isActive } });
    return response.data;
  },
  getById: async (id: number) => {
    const response = await api.get(`/customers/${id}`);
    return response.data;
  },
  create: async (data: any) => {
    const response = await api.post('/customers', data);
    return response.data;
  },
  update: async (id: number, data: any) => {
    const response = await api.put(`/customers/${id}`, data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/customers/${id}`);
  },
  getBilling: async (id: number, startDate?: string, endDate?: string) => {
    const response = await api.get(`/customers/${id}/billing`, {
      params: { start_date: startDate, end_date: endDate },
    });
    return response.data;
  },
  getTopCustomers: async (limit = 10, days = 30) => {
    const response = await api.get('/customers/analytics/top-customers', {
      params: { limit, days },
    });
    return response.data;
  },
};

// Deliveries
export const deliveries = {
  getAll: async (params?: any) => {
    const response = await api.get('/customers/deliveries', { params });
    return response.data;
  },
  create: async (customerId: number, data: any) => {
    const response = await api.post(`/customers/${customerId}/deliveries`, data);
    return response.data;
  },
  update: async (id: number, data: any) => {
    const response = await api.put(`/customers/deliveries/${id}`, data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/customers/deliveries/${id}`);
  },
  getToday: async () => {
    const response = await api.get('/customers/deliveries/today');
    return response.data;
  },
  getCustomerDeliveries: async (customerId: number) => {
    const response = await api.get(`/customers/${customerId}/deliveries`);
    return response.data;
  },
};

// Payments
export const payments = {
  getAll: async (params?: any) => {
    const response = await api.get('/payments', { params });
    return response.data;
  },
  create: async (data: any) => {
    const response = await api.post('/payments', data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/payments/${id}`);
  },
  getTodaySummary: async () => {
    const response = await api.get('/payments/summary/today');
    return response.data;
  },
  getOutstanding: async () => {
    const response = await api.get('/payments/outstanding/all');
    return response.data;
  },
  getMonthlySummary: async (year?: number, month?: number) => {
    const response = await api.get('/payments/monthly/summary', {
      params: { year, month },
    });
    return response.data;
  },
};

// Expenses
export const expenses = {
  getAll: async (params?: any) => {
    const response = await api.get('/expenses', { params });
    return response.data;
  },
  create: async (data: any) => {
    const response = await api.post('/expenses', data);
    return response.data;
  },
  update: async (id: number, data: any) => {
    const response = await api.put(`/expenses/${id}`, data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/expenses/${id}`);
  },
  getTodaySummary: async () => {
    const response = await api.get('/expenses/summary/today');
    return response.data;
  },
  getMonthlySummary: async (year?: number, month?: number) => {
    const response = await api.get('/expenses/summary/monthly', {
      params: { year, month },
    });
    return response.data;
  },
};

// Wastage
export const wastage = {
  getAll: async (params?: any) => {
    const response = await api.get('/expenses/wastage', { params });
    return response.data;
  },
  create: async (data: any) => {
    const response = await api.post('/expenses/wastage', data);
    return response.data;
  },
  delete: async (id: number) => {
    await api.delete(`/expenses/wastage/${id}`);
  },
  getSummary: async (startDate?: string, endDate?: string) => {
    const response = await api.get('/expenses/wastage/summary', {
      params: { start_date: startDate, end_date: endDate },
    });
    return response.data;
  },
};

// Dashboard
export const dashboard = {
  getData: async () => {
    const response = await api.get('/dashboard');
    return response.data;
  },
  getProfitLossReport: async (startDate: string, endDate: string) => {
    const response = await api.post('/dashboard/reports/profit-loss', {
      start_date: startDate,
      end_date: endDate,
    });
    return response.data;
  },
  getMonthlySummary: async (year?: number, month?: number) => {
    const response = await api.get('/dashboard/reports/monthly-summary', {
      params: { year, month },
    });
    return response.data;
  },
};

export default api;
