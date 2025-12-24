export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  role: 'admin' | 'worker';
  is_active: boolean;
  created_at: string;
}

export interface Buffalo {
  id: number;
  tag_number: string;
  breed?: string;
  age?: number;
  lactation_start_date?: string;
  feed_cost_per_day: number;
  status: 'active' | 'dry' | 'sick';
  notes?: string;
  created_at: string;
  updated_at?: string;
}

export interface BuffaloAnalytics {
  buffalo_id: number;
  tag_number: string;
  daily_average: number;
  week_average: number;
  month_average: number;
  lifetime_total: number;
  days_in_lactation?: number;
}

export interface MilkCollection {
  id: number;
  buffalo_id: number;
  date: string;
  time: string;
  quantity_liters: number;
  fat_percentage?: number;
  collected_by?: string;
  notes?: string;
  created_at: string;
}

export interface Customer {
  id: number;
  name: string;
  phone?: string;
  address?: string;
  milk_type: 'cow' | 'buffalo' | 'mixed';
  daily_quantity: number;
  price_per_liter: number;
  delivery_route?: string;
  is_active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface Delivery {
  id: number;
  customer_id: number;
  date: string;
  quantity_delivered: number;
  delivered: boolean;
  notes?: string;
  created_at: string;
}

export interface Payment {
  id: number;
  customer_id: number;
  date: string;
  amount: number;
  mode: 'cash' | 'upi' | 'bank';
  reference_number?: string;
  notes?: string;
  created_at: string;
}

export interface Expense {
  id: number;
  category: 'feed' | 'vet' | 'medicine' | 'labour' | 'electricity' | 'transport' | 'other';
  amount: number;
  date: string;
  description?: string;
  notes?: string;
  created_at: string;
}

export interface Wastage {
  id: number;
  date: string;
  wastage_type: 'spoiled' | 'returned' | 'free' | 'discounted';
  quantity_liters: number;
  value: number;
  reason?: string;
  notes?: string;
  created_at: string;
}

export interface DashboardData {
  today_milk: number;
  today_deliveries: number;
  money_collected_today: number;
  money_pending: number;
  best_buffalo?: {
    id: number;
    tag_number: string;
    average: number;
  };
  worst_buffalo?: {
    id: number;
    tag_number: string;
    average: number;
  };
  profit_today: number;
  profit_month: number;
  active_buffalos: number;
  active_customers: number;
  total_expenses_today: number;
  total_expenses_month: number;
  wastage_today: number;
  wastage_month: number;
}

export interface CustomerBilling {
  customer_id: number;
  customer_name: string;
  total_delivered: number;
  total_amount: number;
  total_paid: number;
  outstanding_dues: number;
}
